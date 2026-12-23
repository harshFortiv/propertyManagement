from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.integrations.base import (
    IntegrationFetchError,
    WebhookConfigurationError,
)
from app.models.conversation import Conversation
from app.models.lead import Lead
from app.models.message import Message
from app.models.user import User
from app.services.inbox.events import inbox_events
from app.services.inbox.outbound_service import OutboundMessageService
from app.services.leads.lead_filter_service import VALID_CHANNELS


CONVERSATION_STATUSES = {"open", "pending", "resolved", "archived"}


class ConversationService:
    @staticmethod
    def visible_query(db: Session, user: User):
        query = db.query(Conversation)
        if user.role != "super_admin":
            query = query.filter(Conversation.assigned_user_id == user.id)
        return query

    @staticmethod
    def get(db: Session, conversation_id: int, user: User) -> Conversation:
        conversation = (
            ConversationService.visible_query(db, user)
            .filter(Conversation.id == conversation_id)
            .first()
        )
        if not conversation:
            raise HTTPException(404, "Conversation not found")
        return conversation

    @staticmethod
    def ensure_for_lead(
        db: Session,
        lead: Lead,
        *,
        external_conversation_id: str | None,
        initial_message: str = "",
        external_message_id: str | None = None,
        sender_name: str = "",
        message_type: str = "text",
        attachment_url: str | None = None,
    ) -> Conversation:
        conversation = None
        if external_conversation_id:
            conversation = (
                db.query(Conversation)
                .filter(
                    Conversation.source_channel == lead.source_channel,
                    Conversation.external_conversation_id
                    == external_conversation_id,
                )
                .first()
            )
        if conversation is None:
            conversation = Conversation(
                lead_id=lead.id,
                source_channel=lead.source_channel,
                external_conversation_id=external_conversation_id,
                assigned_user_id=lead.assigned_user_id,
                status="open",
                is_read=False,
            )
            db.add(conversation)
            db.flush()
        if initial_message or attachment_url:
            MessageService.create_incoming(
                db,
                conversation,
                external_message_id=external_message_id,
                sender_name=sender_name or lead.name,
                content=initial_message,
                message_type=message_type,
                attachment_url=attachment_url,
            )
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def filtered_query(
        db: Session,
        user: User,
        *,
        channel: str | None = None,
        unread: bool = False,
        starred: bool = False,
        archived: bool | None = None,
        status: str | None = None,
        assigned_user_id: int | None = None,
        search: str | None = None,
    ):
        query = ConversationService.visible_query(db, user)
        if channel:
            if channel not in VALID_CHANNELS:
                raise ValueError("Invalid source channel")
            query = query.filter(Conversation.source_channel == channel)
        if unread:
            query = query.filter(Conversation.is_read.is_(False))
        if starred:
            query = query.filter(Conversation.is_starred.is_(True))
        if archived is not None:
            query = query.filter(Conversation.is_archived.is_(archived))
        if status:
            if status not in CONVERSATION_STATUSES:
                raise ValueError("Invalid conversation status")
            query = query.filter(Conversation.status == status)
        if assigned_user_id is not None:
            query = query.filter(Conversation.assigned_user_id == assigned_user_id)
        if search:
            term = f"%{search.strip()}%"
            query = query.join(Lead).filter(
                or_(
                    Lead.name.ilike(term),
                    Lead.email.ilike(term),
                    Lead.phone.ilike(term),
                )
            )
        return query.order_by(Conversation.last_message_at.desc(), Conversation.id.desc())

    @staticmethod
    def serialize(conversation: Conversation) -> dict:
        latest = (
            conversation.messages[-1]
            if conversation.messages
            else None
        )
        return {
            "id": conversation.id,
            "lead_id": conversation.lead_id,
            "source_channel": conversation.source_channel,
            "external_conversation_id": conversation.external_conversation_id,
            "assigned_user_id": conversation.assigned_user_id,
            "assigned_user_name": (
                conversation.assigned_user.full_name
                if conversation.assigned_user
                else None
            ),
            "status": conversation.status,
            "is_read": conversation.is_read,
            "is_starred": conversation.is_starred,
            "is_archived": conversation.is_archived,
            "last_message_at": conversation.last_message_at,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
            "customer": {
                "id": conversation.lead.id,
                "name": conversation.lead.name,
                "email": conversation.lead.email,
                "phone": conversation.lead.phone,
                "source_channel": conversation.lead.source_channel,
                "budget_min": conversation.lead.budget_min,
                "budget_max": conversation.lead.budget_max,
                "location": conversation.lead.location,
                "bhk": conversation.lead.bhk,
                "min_area": conversation.lead.min_area,
                "property_type": conversation.lead.property_type,
                "amenities": conversation.lead.amenities,
                "lead_status": conversation.lead.status,
            },
            "latest_message": (
                MessageService.serialize(latest) if latest else None
            ),
        }

    @staticmethod
    def mark_read(db: Session, conversation: Conversation) -> Conversation:
        conversation.is_read = True
        for message in conversation.messages:
            if message.sender_type == "customer":
                message.is_read = True
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def update_status(
        db: Session, conversation: Conversation, status: str
    ) -> Conversation:
        if status not in CONVERSATION_STATUSES:
            raise HTTPException(422, "Invalid conversation status")
        conversation.status = status
        conversation.is_archived = status == "archived"
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def assign(
        db: Session, conversation: Conversation, user_id: int, actor: User
    ) -> Conversation:
        if actor.role != "super_admin":
            raise HTTPException(403, "Only Super Admin can assign conversations")
        target = db.query(User).filter(User.id == user_id).first()
        if not target or not target.is_active:
            raise HTTPException(404, "Active assigned user not found")
        conversation.assigned_user_id = user_id
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def toggle(
        db: Session, conversation: Conversation, field: str, value: bool
    ) -> Conversation:
        if field not in {"is_starred", "is_archived"}:
            raise HTTPException(422, "Invalid conversation toggle")
        setattr(conversation, field, value)
        if field == "is_archived":
            conversation.status = "archived" if value else "open"
        db.commit()
        db.refresh(conversation)
        return conversation


class MessageService:
    @staticmethod
    def update_external_status(
        db: Session,
        channel: str,
        external_message_id: str,
        delivery_status: str,
    ) -> bool:
        if delivery_status not in {"sent", "delivered", "read", "failed"}:
            return False
        message = (
            db.query(Message)
            .join(Conversation)
            .filter(
                Conversation.source_channel == channel,
                Message.external_message_id == external_message_id,
            )
            .first()
        )
        if not message:
            return False
        message.delivery_status = delivery_status
        if delivery_status == "read":
            message.is_read = True
        db.commit()
        inbox_events.publish(
            {
                "type": "delivery",
                "conversation_id": message.conversation_id,
                "assigned_user_id": message.conversation.assigned_user_id,
            }
        )
        return True

    @staticmethod
    def create_incoming(
        db: Session,
        conversation: Conversation,
        *,
        external_message_id: str | None,
        sender_name: str,
        content: str,
        message_type: str = "text",
        attachment_url: str | None = None,
    ) -> Message | None:
        if external_message_id:
            existing = (
                db.query(Message)
                .filter(
                    Message.conversation_id == conversation.id,
                    Message.external_message_id == external_message_id,
                )
                .first()
            )
            if existing:
                return None
        message = Message(
            conversation_id=conversation.id,
            external_message_id=external_message_id,
            sender_type="customer",
            sender_name=sender_name,
            message_type=message_type,
            content=content,
            attachment_url=attachment_url,
            delivery_status="delivered",
            is_read=False,
        )
        db.add(message)
        db.flush()
        conversation.is_read = False
        conversation.last_message_at = message.created_at
        conversation.updated_at = datetime.utcnow()
        inbox_events.publish(
            {
                "type": "message",
                "conversation_id": conversation.id,
                "assigned_user_id": conversation.assigned_user_id,
            }
        )
        return message

    @staticmethod
    def serialize(message: Message) -> dict:
        return {
            "id": message.id,
            "conversation_id": message.conversation_id,
            "external_message_id": message.external_message_id,
            "sender_type": message.sender_type,
            "sender_name": message.sender_name,
            "message_type": message.message_type,
            "content": message.content,
            "attachment_url": message.attachment_url,
            "delivery_status": message.delivery_status,
            "is_read": message.is_read,
            "created_at": message.created_at,
        }

    @staticmethod
    def create_outgoing(
        db: Session,
        conversation: Conversation,
        actor: User,
        *,
        content: str,
        message_type: str = "text",
        attachment_url: str | None = None,
        retry_message_id: int | None = None,
    ) -> Message:
        if retry_message_id:
            message = (
                db.query(Message)
                .filter(
                    Message.id == retry_message_id,
                    Message.conversation_id == conversation.id,
                    Message.sender_type == "agent",
                    Message.delivery_status == "failed",
                )
                .first()
            )
            if not message:
                raise HTTPException(404, "Failed message not found")
        else:
            message = Message(
                conversation_id=conversation.id,
                sender_type="agent",
                sender_name=actor.full_name,
                message_type=message_type,
                content=content,
                attachment_url=attachment_url,
                delivery_status="pending",
                is_read=True,
            )
            db.add(message)
            db.flush()

        try:
            if conversation.source_channel in {"website", "manual", "other"}:
                external_message_id = ""
                delivery_status = "sent"
            else:
                recipient = conversation.external_conversation_id
                if not recipient:
                    raise WebhookConfigurationError(
                        "Conversation has no external recipient identifier"
                    )
                external_message_id = OutboundMessageService.send(
                    conversation.source_channel,
                    recipient,
                    content,
                    attachment_url,
                )
                delivery_status = "sent"
            message.external_message_id = external_message_id or None
            message.delivery_status = delivery_status
        except (WebhookConfigurationError, IntegrationFetchError) as exc:
            message.delivery_status = "failed"
            conversation.last_message_at = message.created_at
            db.commit()
            db.refresh(message)
            raise HTTPException(503, str(exc)) from exc

        conversation.last_message_at = message.created_at
        conversation.is_read = True
        db.commit()
        db.refresh(message)
        inbox_events.publish(
            {
                "type": "message",
                "conversation_id": conversation.id,
                "assigned_user_id": conversation.assigned_user_id,
            }
        )
        return message
