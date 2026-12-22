from app.models.lead import Lead

def create_lead(db, payload):
    data = dict(payload)
    data["amenities"] = "|".join(data.get("amenities", []))
    lead = Lead(**data)
    db.add(lead); db.commit(); db.refresh(lead)
    return lead
