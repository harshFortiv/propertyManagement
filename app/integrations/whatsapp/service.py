from typing import Any

from app.integrations.base import ExternalLead, WebhookPayloadError
from app.services.leads.lead_service import LeadService
from app.services.inbox.conversation_service import ConversationService, MessageService


class WhatsAppLeadAdapter:
    def parse(self, payload: dict[str, Any]) -> list[ExternalLead]:
        if payload.get("object") != "whatsapp_business_account":
            raise WebhookPayloadError("Expected a WhatsApp webhook payload")
        entries = payload.get("entry")
        if not isinstance(entries, list):
            raise WebhookPayloadError("WhatsApp webhook entry is missing")

        leads: list[ExternalLead] = []
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            for change in entry.get("changes", []):
                value = change.get("value") if isinstance(change, dict) else None
                if not isinstance(value, dict):
                    continue
                contacts = value.get("contacts", [])
                contact = contacts[0] if isinstance(contacts, list) and contacts else {}
                profile = contact.get("profile", {}) if isinstance(contact, dict) else {}
                name = profile.get("name", "") if isinstance(profile, dict) else ""
                phone = contact.get("wa_id", "") if isinstance(contact, dict) else ""
                for message in value.get("messages", []):
                    if not isinstance(message, dict) or not message.get("id"):
                        continue
                    text = message.get("text")
                    message_text = text.get("body", "") if isinstance(text, dict) else ""
                    leads.append(
                        ExternalLead(
                            external_lead_id=str(message["id"]),
                            name=str(name or f"WhatsApp contact {phone}".strip()),
                            phone=str(phone or message.get("from", "")),
                            message=str(message_text),
                            external_conversation_id=str(
                                phone or message.get("from", "")
                            ),
                            external_message_id=str(message["id"]),
                            sender_name=str(name or "WhatsApp customer"),
                        )
                    )
        if not leads:
            raise WebhookPayloadError("No supported WhatsApp lead event was found")
        return leads


class WhatsAppIntegrationService:
    def __init__(self, adapter: WhatsAppLeadAdapter | None = None):
        self.adapter = adapter or WhatsAppLeadAdapter()

    def ingest(self, db, payload: dict[str, Any]) -> dict[str, Any]:
        created = 0
        duplicates = 0
        status_updates = 0
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                for status in value.get("statuses", []):
                    if (
                        isinstance(status, dict)
                        and status.get("id")
                        and status.get("status")
                    ):
                        status_updates += int(
                            MessageService.update_external_status(
                                db,
                                "whatsapp",
                                str(status["id"]),
                                str(status["status"]),
                            )
                        )
        try:
            parsed = self.adapter.parse(payload)
        except WebhookPayloadError:
            if status_updates == 0:
                raise
            parsed = []
        for external in parsed:
            result = LeadService.create_external(
                db,
                source_channel="whatsapp",
                external_lead_id=external.external_lead_id,
                name=external.name,
                email=external.email,
                phone=external.phone,
                source_campaign=external.source_campaign,
                source_ad_id=external.source_ad_id,
                message=external.message,
            )
            if result is None:
                duplicates += 1
                lead = LeadService.find_external(
                    db, "whatsapp", external.external_lead_id
                )
            else:
                created += 1
                lead = result
            if lead:
                ConversationService.ensure_for_lead(
                    db,
                    lead,
                    external_conversation_id=external.external_conversation_id,
                    initial_message=external.message,
                    external_message_id=external.external_message_id,
                    sender_name=external.sender_name,
                )
        return {
            "status": "processed",
            "created": created,
            "duplicates": duplicates,
            "status_updates": status_updates,
        }
