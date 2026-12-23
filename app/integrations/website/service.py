from typing import Any

from app.services.leads.lead_service import LeadService
from app.services.inbox.conversation_service import ConversationService


class WebsiteLeadService:
    def create(self, db, payload: dict[str, Any]):
        data = dict(payload)
        data.pop("source_channel", None)
        data.pop("external_lead_id", None)
        data.pop("assigned_user_id", None)
        if isinstance(data.get("amenities"), list):
            data["amenities"] = "|".join(data["amenities"])
        lead = LeadService.create(db, source_channel="website", **data)
        ConversationService.ensure_for_lead(
            db,
            lead,
            external_conversation_id=f"website-{lead.id}",
            initial_message=data.get("message", ""),
            sender_name=lead.name,
        )
        return lead
