from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.lead import Lead
from app.models.lead_activity import LeadActivity
from app.models.user import User
from app.routes.auth import require_super_admin
from app.schemas.lead import (
    LeadAssignmentUpdate,
    LeadManualCreate,
    LeadStatusUpdate,
)
from app.services.leads.lead_activity_service import LeadActivityService
from app.services.leads.lead_assignment_service import LeadAssignmentService
from app.services.leads.lead_filter_service import (
    LeadFilterService,
    VALID_CHANNELS,
)
from app.services.leads.lead_service import LeadService
from app.services.inbox.conversation_service import ConversationService


router = APIRouter(prefix="/api/leads", tags=["leads"])


@router.get("")
def list_leads(
    channel: str | None = None,
    status: str | None = None,
    search: str | None = None,
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    try:
        query = LeadFilterService.filtered_query(
            db,
            user,
            channel=channel,
            status=status,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return [
        LeadFilterService.serialize(lead)
        for lead in query.offset(offset).limit(limit).all()
    ]


@router.get("/analytics")
def lead_analytics(
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    all_stats = LeadService.analytics(db, user)
    channels = [
        LeadService.analytics(db, user, channel) for channel in sorted(VALID_CHANNELS)
    ]
    return {"all": all_stats, "channels": channels}


@router.get("/analytics/{channel}")
def channel_analytics(
    channel: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    try:
        return LeadService.analytics(db, user, channel)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@router.get("/channel/{channel}")
def channel_leads(
    channel: str,
    status: str | None = None,
    search: str | None = None,
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    try:
        query = LeadFilterService.filtered_query(
            db,
            user,
            channel=channel,
            status=status,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return [
        LeadFilterService.serialize(lead)
        for lead in query.offset(offset).limit(limit).all()
    ]


@router.post("/manual")
def create_manual_lead(
    payload: LeadManualCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    data = payload.model_dump()
    if isinstance(data.get("amenities"), list):
        data["amenities"] = "|".join(data["amenities"])
    requested_assignment = data.pop("assigned_user_id", None)
    if user.role == "super_admin":
        assigned_user_id = requested_assignment
    else:
        assigned_user_id = user.id
    if assigned_user_id is not None:
        target = db.query(User).filter(User.id == assigned_user_id).first()
        if not target or not target.is_active:
            raise HTTPException(404, "Active assigned user not found")
    lead = LeadService.create(
        db,
        "manual",
        assigned_user_id=assigned_user_id,
        **data,
    )
    ConversationService.ensure_for_lead(
        db,
        lead,
        external_conversation_id=f"manual-{lead.id}",
        initial_message=data.get("message", ""),
        sender_name=lead.name,
    )
    return LeadFilterService.serialize(lead)


@router.get("/{lead_id}")
def lead_detail(
    lead_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    lead = LeadService.get(db, lead_id, user)
    return LeadFilterService.serialize(lead)


@router.patch("/{lead_id}/status")
def update_lead_status(
    lead_id: int,
    payload: LeadStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    lead = LeadService.get(db, lead_id, user)
    return LeadFilterService.serialize(
        LeadService.update_status(db, lead, payload.status, user)
    )


@router.patch("/{lead_id}/assign")
def assign_lead(
    lead_id: int,
    payload: LeadAssignmentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    lead = LeadService.get(db, lead_id, user)
    return LeadFilterService.serialize(
        LeadAssignmentService.assign(
            db, lead, payload.assigned_user_id, user
        )
    )


@router.get("/{lead_id}/activities")
def lead_activities(
    lead_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_super_admin),
):
    LeadService.get(db, lead_id, user)
    activities = (
        db.query(LeadActivity)
        .filter(LeadActivity.lead_id == lead_id)
        .order_by(LeadActivity.created_at.desc())
        .all()
    )
    return [LeadActivityService.serialize(activity) for activity in activities]
