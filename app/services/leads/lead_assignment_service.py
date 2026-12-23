from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.user import User
from app.services.leads.lead_activity_service import LeadActivityService


class LeadAssignmentService:
    @staticmethod
    def assign(db: Session, lead: Lead, assigned_user_id: int, actor: User) -> Lead:
        if actor.role != "super_admin":
            raise HTTPException(403, "Only Super Admin can assign leads")
        target = db.query(User).filter(User.id == assigned_user_id).first()
        if not target or not target.is_active:
            raise HTTPException(404, "Active assigned user not found")
        old_user_id = lead.assigned_user_id
        lead.assigned_user_id = assigned_user_id
        LeadActivityService.record(
            db,
            lead.id,
            "assignment",
            note=f"Assigned to {target.full_name}",
            user_id=actor.id,
        )
        db.commit()
        db.refresh(lead)
        return lead
