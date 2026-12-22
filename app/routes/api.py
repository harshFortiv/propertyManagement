from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.property import PropertyCreate
from app.services.inventory import list_properties, create_property, import_properties
from app.services.recommendation import recommend
from app.services.lead import create_lead
from app.services.nlp.requirement_extractor import RequirementExtractor
from app.models.feedback import BuyerFeedback
from app.routes.auth import bearer_user, super_admin_required
from app.models.user import User

router = APIRouter(prefix="/api")

@router.get("/health")
def health(): return {"status": "ok"}

@router.get("/properties")
def properties(location: str | None = None, max_price: float | None = None, bhk: int | None = None, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    rows = list_properties(db, location, max_price, bhk)
    return [{
        "id": row.id, "title": row.title, "location": row.location, "price": row.price, "bhk": row.bhk,
        "carpet_area": row.carpet_area, "property_type": row.property_type,
        "possession_date": row.possession_date, "amenities": row.amenities, "description": row.description,
        "status": row.status, "owner_id": row.owner_id,
        "owner_name": row.owner.full_name if row.owner else None,
    } for row in rows]

@router.post("/properties")
def add_property(payload: PropertyCreate, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    data = payload.model_dump(exclude={"owner_id"}, errors="ignore") if False else payload.model_dump()
    data.pop("owner_id", None)
    data["owner_id"] = user.id
    return create_property(db, data)


@router.patch("/properties/{property_id}")
def update_property(property_id: int, payload: PropertyCreate, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    from app.models.property import Property
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(404, "Property not found")
    if user.role != "super_admin" and prop.owner_id != user.id:
        raise HTTPException(403, "You can edit only your own properties")
    values = payload.model_dump()
    values["amenities"] = "|".join(values.get("amenities", [])) if isinstance(values.get("amenities"), list) else values.get("amenities", "")
    for key, value in values.items():
        setattr(prop, key, value)
    db.commit()
    db.refresh(prop)
    return prop


@router.delete("/properties/{property_id}")
def delete_property(property_id: int, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    from app.models.property import Property
    from app.models.property_media import PropertyMedia
    from app.services.media.storage_service import LocalStorageService
    from app.core.config import PROPERTY_MEDIA_ROOT
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(404, "Property not found")
    if user.role != "super_admin" and prop.owner_id != user.id:
        raise HTTPException(403, "You can delete only your own properties")
    media = db.query(PropertyMedia).filter(PropertyMedia.property_id == property_id).all()
    storage = LocalStorageService(PROPERTY_MEDIA_ROOT)
    for item in media:
        storage.delete(item.file_path)
    db.delete(prop)
    db.commit()
    return {"deleted": property_id}

@router.post("/inventory/import")
async def import_inventory(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".csv"): raise HTTPException(400, "Please upload a CSV file")
    try: count = import_properties(db, await file.read())
    except (ValueError, KeyError, UnicodeDecodeError) as exc: raise HTTPException(400, f"Invalid CSV: {exc}")
    return {"created": count}

@router.post("/recommendations")
def recommendations(payload: dict, db: Session = Depends(get_db)):
    preferences = payload.get("preferences", payload)
    buyer_key = payload.get("buyer_key")
    if buyer_key:
        from app.services.recommendation.personalisation import apply_feedback_adjustment
        feedback = db.query(BuyerFeedback).filter(BuyerFeedback.buyer_key == buyer_key).all()
        preferences = apply_feedback_adjustment(preferences, feedback)
    properties = list_properties(db)
    ranked = recommend(properties, preferences, int(payload.get("limit", 10)))
    lead_data = payload.get("lead")
    lead_id = None
    if lead_data:
        lead = create_lead(db, {**lead_data, **{k:v for k,v in preferences.items() if k in {"budget_min","budget_max","location","bhk","min_area","property_type","possession","amenities"}}})
        lead_id = lead.id
    return {"lead_id": lead_id, "count": len(ranked), "recommendations": [
        {"property": {k:getattr(x["property"],k) for k in ["id","title","location","price","bhk","carpet_area","property_type","possession_date","amenities","description"]},
         "score": x["score"], "reasons": x["reasons"],
         "ranking_breakdown": x.get("ranking_breakdown", x.get("components", {})),
         "explanations": x["reasons"]} for x in ranked]}


class NLPRequest(BaseModel):
    text: str


@router.post("/nlp/extract")
def extract_nlp(payload: NLPRequest):
    return RequirementExtractor().extract(payload.text)


class FeedbackRequest(BaseModel):
    buyer_key: str
    property_id: int
    status: str
    lead_id: int | None = None


@router.post("/feedback")
def create_feedback(payload: FeedbackRequest, db: Session = Depends(get_db)):
    allowed = {"Interested", "Not Interested", "Shortlisted", "Contacted",
               "interested", "not_interested", "shortlisted", "contacted"}
    if payload.status not in allowed:
        raise HTTPException(422, "Invalid feedback status")
    prop = db.query(__import__("app.models.property", fromlist=["Property"]).Property).filter_by(id=payload.property_id).first()
    if not prop:
        raise HTTPException(404, "Property not found")
    status = payload.status.lower().replace(" ", "_")
    row = BuyerFeedback(buyer_key=payload.buyer_key, property_id=payload.property_id,
                        lead_id=payload.lead_id, status=status, property_type=prop.property_type)
    db.add(row); db.commit(); db.refresh(row)
    return {"id": row.id, "buyer_key": row.buyer_key, "property_id": row.property_id, "status": row.status}


@router.get("/feedback")
def get_feedback(buyer_key: str, db: Session = Depends(get_db)):
    rows = db.query(BuyerFeedback).filter(BuyerFeedback.buyer_key == buyer_key).order_by(BuyerFeedback.id.desc()).all()
    return [{"id": r.id, "property_id": r.property_id, "status": r.status, "lead_id": r.lead_id} for r in rows]

@router.get("/leads")
def leads(db: Session = Depends(get_db)):
    from app.models.lead import Lead
    return db.query(Lead).order_by(Lead.id.desc()).all()
