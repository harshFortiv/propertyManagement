import asyncio
import json

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.user import User
from app.routes.auth import require_super_admin
from app.schemas.inbox import (
    ConversationAssignmentUpdate,
    ConversationStatusUpdate,
    ConversationToggle,
    MessageCreate,
)
from app.services.auth.token_service import decode_token
from app.services.inbox.conversation_service import (
    ConversationService,
    MessageService,
)
from app.services.inbox.events import inbox_events
from app.services.leads.lead_filter_service import VALID_CHANNELS


router = APIRouter(prefix="/api/inbox", tags=["inbox"])


@router.get("/conversations")
def conversations(
    channel: str | None = None,
    unread: bool = False,
    starred: bool = False,
    archived: bool | None = None,
    status: str | None = None,
    assigned_user_id: int | None = None,
    search: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    try:
        query = ConversationService.filtered_query(
            db,
            user,
            channel=channel,
            unread=unread,
            starred=starred,
            archived=archived,
            status=status,
            assigned_user_id=assigned_user_id,
            search=search,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    rows = query.offset(offset).limit(limit).all()
    return [ConversationService.serialize(row) for row in rows]


@router.get("/unread-counts")
def unread_counts(
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    query = ConversationService.visible_query(db, user).filter(
        Conversation.is_read.is_(False)
    )
    all_count = query.count()
    channels = {}
    for channel in sorted(VALID_CHANNELS):
        channels[channel] = query.filter(
            Conversation.source_channel == channel
        ).count()
    return {"all": all_count, "channels": channels}


@router.get("/conversations/{conversation_id}")
def conversation_detail(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    data = ConversationService.serialize(conversation)
    data["messages"] = [
        MessageService.serialize(message) for message in conversation.messages
    ]
    return data


@router.get("/conversations/{conversation_id}/messages")
def conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    return [
        MessageService.serialize(message)
        for message in conversation.messages
    ]


@router.post("/conversations/{conversation_id}/messages")
def send_message(
    conversation_id: int,
    payload: MessageCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    if not payload.content and not payload.attachment_url:
        raise HTTPException(422, "Message content or attachment is required")
    message = MessageService.create_outgoing(
        db,
        conversation,
        user,
        content=payload.content,
        message_type=payload.message_type,
        attachment_url=payload.attachment_url,
        retry_message_id=payload.retry_message_id,
    )
    return MessageService.serialize(message)


@router.patch("/conversations/{conversation_id}/read")
def mark_conversation_read(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    return ConversationService.serialize(
        ConversationService.mark_read(db, conversation)
    )


@router.patch("/conversations/{conversation_id}/status")
def update_conversation_status(
    conversation_id: int,
    payload: ConversationStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    return ConversationService.serialize(
        ConversationService.update_status(db, conversation, payload.status)
    )


@router.patch("/conversations/{conversation_id}/assign")
def assign_conversation(
    conversation_id: int,
    payload: ConversationAssignmentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    return ConversationService.serialize(
        ConversationService.assign(
            db, conversation, payload.assigned_user_id, user
        )
    )


@router.patch("/conversations/{conversation_id}/star")
def star_conversation(
    conversation_id: int,
    payload: ConversationToggle,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    return ConversationService.serialize(
        ConversationService.toggle(
            db, conversation, "is_starred", payload.value
        )
    )


@router.patch("/conversations/{conversation_id}/archive")
def archive_conversation(
    conversation_id: int,
    payload: ConversationToggle,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    conversation = ConversationService.get(db, conversation_id, user)
    return ConversationService.serialize(
        ConversationService.toggle(
            db, conversation, "is_archived", payload.value
        )
    )


@router.get("/events")
async def inbox_events_stream(
    token: str = Query(...),
    db: Session = Depends(get_db),
):
    try:
        payload = decode_token(token, "access")
        user = db.query(User).filter(User.id == int(payload["sub"])).first()
    except (ValueError, KeyError, TypeError):
        raise HTTPException(401, "Invalid or expired token")
    if not user or not user.is_active:
        raise HTTPException(401, "Inactive or unknown account")
    if user.role != "super_admin":
        raise HTTPException(403, "Super Admin access required")

    subscriber_id, queue = inbox_events.subscribe()

    async def stream():
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=15)
                    if (
                        user.role == "super_admin"
                        or event.get("assigned_user_id") == user.id
                    ):
                        yield f"data: {json.dumps(event)}\n\n"
                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"
        finally:
            inbox_events.unsubscribe(subscriber_id)

    return StreamingResponse(stream(), media_type="text/event-stream")
