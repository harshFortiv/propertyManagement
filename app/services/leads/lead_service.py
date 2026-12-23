from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.lead_activity import LeadActivity
from app.models.user import User
from app.services.leads.lead_activity_service import LeadActivityService
from app.services.leads.lead_filter_service import (
    LeadFilterService,
    VALID_CHANNELS,
    VALID_STATUSES,
)


class LeadService:
    @staticmethod
    def create(db: Session, source_channel: str, **payload) -> Lead:
        if source_channel not in VALID_CHANNELS:
            raise ValueError("Invalid source channel")
        defaults = {
            "email": "",
            "phone": "",
            "source_campaign": "",
            "source_ad_id": "",
            "message": "",
            "status": "new",
            "budget_min": 0,
            "budget_max": 0,
            "location": "",
            "bhk": 2,
            "min_area": 0,
            "property_type": "",
            "possession": "",
            "amenities": "",
        }
        for key, value in defaults.items():
            payload.setdefault(key, value)
        lead = Lead(source_channel=source_channel, **payload)
        db.add(lead)
        db.flush()
        LeadActivityService.record(db, lead.id, "created", user_id=None)
        db.commit()
        db.refresh(lead)
        return lead

    @staticmethod
    def create_external(
        db: Session,
        *,
        source_channel: str,
        external_lead_id: str,
        name: str,
        email: str = "",
        phone: str = "",
        source_campaign: str = "",
        source_ad_id: str = "",
        message: str = "",
    ) -> Lead | None:
        existing = (
            db.query(Lead)
            .filter(
                Lead.source_channel == source_channel,
                Lead.external_lead_id == external_lead_id,
            )
            .first()
        )
        if existing:
            return None
        try:
            return LeadService.create(
                db,
                source_channel,
                external_lead_id=external_lead_id,
                name=name,
                email=email,
                phone=phone,
                source_campaign=source_campaign,
                source_ad_id=source_ad_id,
                message=message,
            )
        except IntegrityError as exc:
            db.rollback()
            if _is_duplicate_external_lead(exc):
                return None
            raise

    @staticmethod
    def find_external(
        db: Session, source_channel: str, external_lead_id: str
    ) -> Lead | None:
        return (
            db.query(Lead)
            .filter(
                Lead.source_channel == source_channel,
                Lead.external_lead_id == external_lead_id,
            )
            .first()
        )

    @staticmethod
    def get(db: Session, lead_id: int, user: User) -> Lead:
        lead = LeadFilterService.visible_query(db, user).filter(Lead.id == lead_id).first()
        if not lead:
            raise HTTPException(404, "Lead not found")
        return lead

    @staticmethod
    def update_status(db: Session, lead: Lead, status: str, actor: User) -> Lead:
        if status not in VALID_STATUSES:
            raise HTTPException(422, "Invalid lead status")
        old_status = lead.status
        if old_status == status:
            return lead
        lead.status = status
        LeadActivityService.record(
            db,
            lead.id,
            "status_change",
            old_status=old_status,
            new_status=status,
            user_id=actor.id,
        )
        db.commit()
        db.refresh(lead)
        return lead

    @staticmethod
    def analytics(db: Session, user: User, channel: str | None = None) -> dict:
        if channel and channel not in VALID_CHANNELS:
            raise ValueError("Invalid source channel")
        query = LeadFilterService.visible_query(db, user)
        if channel:
            query = query.filter(Lead.source_channel == channel)
        leads = query.all()
        total = len(leads)
        counts = {
            status: sum(1 for lead in leads if lead.status == status)
            for status in VALID_STATUSES
        }
        response_minutes: list[float] = []
        lead_ids = [lead.id for lead in leads]
        if lead_ids:
            activities = (
                db.query(LeadActivity)
                .filter(
                    LeadActivity.lead_id.in_(lead_ids),
                    LeadActivity.activity_type == "status_change",
                )
                .order_by(LeadActivity.created_at.asc())
                .all()
            )
            first_activity: dict[int, datetime] = {}
            for activity in activities:
                first_activity.setdefault(activity.lead_id, activity.created_at)
            for lead in leads:
                first = first_activity.get(lead.id)
                if first:
                    response_minutes.append((first - lead.created_at).total_seconds() / 60)
        return {
            "channel": channel or "all",
            "total": total,
            "new": counts["new"],
            "contacted": counts["contacted"],
            "interested": counts["interested"],
            "converted": counts["converted"],
            "conversion_percentage": (
                round(counts["converted"] / total * 100, 2) if total else 0
            ),
            "average_response_minutes": (
                round(sum(response_minutes) / len(response_minutes), 2)
                if response_minutes
                else None
            ),
        }


def _is_duplicate_external_lead(exc: IntegrityError) -> bool:
    original = exc.orig
    if getattr(original, "pgcode", None) == "23505":
        return True
    message = str(original).lower()
    return "unique" in message or "duplicate" in message
