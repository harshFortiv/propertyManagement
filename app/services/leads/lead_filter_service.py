from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.user import User


VALID_CHANNELS = {"instagram", "whatsapp", "facebook", "website", "manual", "other"}
VALID_STATUSES = {"new", "contacted", "interested", "converted"}


class LeadFilterService:
    @staticmethod
    def visible_query(db: Session, user: User):
        query = db.query(Lead)
        if user.role != "super_admin":
            query = query.filter(Lead.assigned_user_id == user.id)
        return query

    @staticmethod
    def filtered_query(
        db: Session,
        user: User,
        *,
        channel: str | None = None,
        status: str | None = None,
        search: str | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ):
        query = LeadFilterService.visible_query(db, user)
        if channel:
            if channel not in VALID_CHANNELS:
                raise ValueError("Invalid source channel")
            query = query.filter(Lead.source_channel == channel)
        if status:
            if status not in VALID_STATUSES:
                raise ValueError("Invalid lead status")
            query = query.filter(Lead.status == status)
        if search:
            term = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    Lead.name.ilike(term),
                    Lead.email.ilike(term),
                    Lead.phone.ilike(term),
                    Lead.source_campaign.ilike(term),
                )
            )

        sort_columns = {
            "created_at": Lead.created_at,
            "name": Lead.name,
            "status": Lead.status,
            "source_channel": Lead.source_channel,
        }
        column = sort_columns.get(sort_by, Lead.created_at)
        query = query.order_by(column.desc() if sort_order == "desc" else column.asc())
        return query

    @staticmethod
    def serialize(lead: Lead) -> dict:
        return {
            "id": lead.id,
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
            "source_channel": lead.source_channel,
            "external_lead_id": lead.external_lead_id,
            "source_campaign": lead.source_campaign,
            "source_ad_id": lead.source_ad_id,
            "message": lead.message,
            "status": lead.status,
            "assigned_user_id": lead.assigned_user_id,
            "assigned_user_name": (
                lead.assigned_user.full_name if lead.assigned_user else None
            ),
            "created_at": lead.created_at,
            "updated_at": lead.updated_at,
            "budget_min": lead.budget_min,
            "budget_max": lead.budget_max,
            "location": lead.location,
            "bhk": lead.bhk,
            "min_area": lead.min_area,
            "property_type": lead.property_type,
            "possession": lead.possession,
            "amenities": lead.amenities,
        }
