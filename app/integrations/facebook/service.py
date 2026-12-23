from typing import Any

import httpx

from app.integrations.base import (
    ExternalLead,
    IntegrationFetchError,
    WebhookPayloadError,
    require_env,
)
from app.services.leads.lead_service import LeadService
from app.services.inbox.conversation_service import ConversationService, MessageService


class FacebookLeadAdapter:
    def parse(self, payload: dict[str, Any]) -> list[ExternalLead]:
        if payload.get("object") != "page":
            raise WebhookPayloadError("Expected a Facebook Lead Ads webhook payload")
        entries = payload.get("entry")
        if not isinstance(entries, list):
            raise WebhookPayloadError("Facebook webhook entry is missing")
        leads: list[ExternalLead] = []
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            for change in entry.get("changes", []):
                value = change.get("value") if isinstance(change, dict) else None
                if isinstance(value, dict) and value.get("leadgen_id"):
                    leads.append(
                        ExternalLead(
                            external_lead_id=str(value["leadgen_id"]),
                            name="",
                            source_ad_id=str(value.get("ad_id", "")),
                        )
                    )
            for event in entry.get("messaging", []):
                if not isinstance(event, dict):
                    continue
                message = event.get("message")
                sender = event.get("sender")
                if not isinstance(message, dict) or not isinstance(sender, dict):
                    continue
                external_id = message.get("mid")
                sender_id = sender.get("id")
                if not external_id or not sender_id:
                    continue
                leads.append(
                    ExternalLead(
                        external_lead_id=str(external_id),
                        name=f"Facebook contact {sender_id}".strip(),
                        message=str(message.get("text", "")),
                        external_conversation_id=str(sender_id),
                        external_message_id=str(external_id),
                        sender_name=f"Facebook contact {sender_id}".strip(),
                    )
                )
        if not leads:
            raise WebhookPayloadError("No supported Facebook lead event was found")
        return leads

    def fetch_lead(self, external_lead_id: str) -> ExternalLead:
        token = require_env("FACEBOOK_ACCESS_TOKEN")
        version = require_env("FACEBOOK_GRAPH_API_VERSION")
        url = f"https://graph.facebook.com/{version}/{external_lead_id}"
        try:
            response = httpx.get(
                url,
                params={
                    "access_token": token,
                    "fields": "created_time,ad_id,form_id,field_data",
                },
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise IntegrationFetchError(
                "Unable to retrieve the Facebook lead from Graph API"
            ) from exc
        if not isinstance(data, dict):
            raise IntegrationFetchError("Facebook Graph API returned invalid data")
        fields = data.get("field_data", [])
        return ExternalLead(
            external_lead_id=external_lead_id,
            name=_field(fields, "full_name", "name"),
            email=_field(fields, "email"),
            phone=_field(fields, "phone_number", "phone"),
            source_campaign=_field(fields, "campaign_name", "campaign"),
            source_ad_id=str(data.get("ad_id", "")),
            message=_field(fields, "message", "notes"),
        )


class FacebookIntegrationService:
    def __init__(self, adapter: FacebookLeadAdapter | None = None):
        self.adapter = adapter or FacebookLeadAdapter()

    def ingest(self, db, payload: dict[str, Any]) -> dict[str, Any]:
        created = 0
        duplicates = 0
        status_updates = 0
        for entry in payload.get("entry", []):
            for event in entry.get("messaging", []):
                delivery = event.get("delivery", {})
                read = event.get("read", {})
                ids = delivery.get("mids", []) if isinstance(delivery, dict) else []
                for external_id in ids:
                    status_updates += int(
                        MessageService.update_external_status(
                            db, "facebook", str(external_id), "delivered"
                        )
                    )
                if isinstance(read, dict) and read.get("mid"):
                    status_updates += int(
                        MessageService.update_external_status(
                            db, "facebook", str(read["mid"]), "read"
                        )
                    )
        try:
            parsed = self.adapter.parse(payload)
        except WebhookPayloadError:
            if status_updates == 0:
                raise
            parsed = []
        for external in parsed:
            lead_data = external
            if not lead_data.name:
                lead_data = self.adapter.fetch_lead(external.external_lead_id)
            result = LeadService.create_external(
                db,
                source_channel="facebook",
                external_lead_id=lead_data.external_lead_id,
                name=lead_data.name or "Facebook Lead",
                email=lead_data.email,
                phone=lead_data.phone,
                source_campaign=lead_data.source_campaign,
                source_ad_id=lead_data.source_ad_id or external.source_ad_id,
                message=lead_data.message,
            )
            if result is None:
                duplicates += 1
                lead = LeadService.find_external(
                    db, "facebook", lead_data.external_lead_id
                )
            else:
                created += 1
                lead = result
            if lead:
                ConversationService.ensure_for_lead(
                    db,
                    lead,
                    external_conversation_id=(
                        external.external_conversation_id
                        or f"facebook-{lead.id}"
                    ),
                    initial_message=lead_data.message,
                    sender_name=lead_data.name,
                )
        return {
            "status": "processed",
            "created": created,
            "duplicates": duplicates,
            "status_updates": status_updates,
        }


def _field(field_data: Any, *names: str) -> str:
    from app.integrations.base import field_value

    return field_value(field_data, *names)
