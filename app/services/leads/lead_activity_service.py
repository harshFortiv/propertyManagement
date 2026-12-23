from sqlalchemy.orm import Session

from app.models.lead_activity import LeadActivity


class LeadActivityService:
    @staticmethod
    def record(
        db: Session,
        lead_id: int,
        activity_type: str,
        *,
        old_status: str | None = None,
        new_status: str | None = None,
        note: str = "",
        user_id: int | None = None,
    ) -> LeadActivity:
        activity = LeadActivity(
            lead_id=lead_id,
            activity_type=activity_type,
            old_status=old_status,
            new_status=new_status,
            note=note,
            user_id=user_id,
        )
        db.add(activity)
        return activity

    @staticmethod
    def serialize(activity: LeadActivity) -> dict:
        return {
            "id": activity.id,
            "lead_id": activity.lead_id,
            "activity_type": activity.activity_type,
            "old_status": activity.old_status,
            "new_status": activity.new_status,
            "note": activity.note,
            "user_id": activity.user_id,
            "user_name": activity.user.full_name if activity.user else None,
            "created_at": activity.created_at,
        }
