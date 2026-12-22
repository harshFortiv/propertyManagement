import csv, io
from sqlalchemy.orm import Session
from app.models.property import Property

def list_properties(db: Session, location=None, max_price=None, bhk=None):
    q = db.query(Property).filter(Property.status == "active")
    if location: q = q.filter(Property.location.ilike(f"%{location}%"))
    if max_price: q = q.filter(Property.price <= max_price)
    if bhk: q = q.filter(Property.bhk == bhk)
    return q.order_by(Property.id.desc()).all()

def create_property(db, data):
    values = dict(data)
    values["amenities"] = "|".join(values.get("amenities", [])) if isinstance(values.get("amenities"), list) else values.get("amenities", "")
    obj = Property(**values)
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def import_properties(db, content: bytes):
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    created = 0
    for row in reader:
        amenities = row.get("amenities", "").replace(",", "|")
        obj = Property(title=row["title"], location=row["location"], price=float(row["price"]),
            bhk=int(row["bhk"]), carpet_area=int(row["carpet_area"]),
            property_type=row.get("property_type") or "Apartment",
            possession_date=row.get("possession_date") or "2026-12-31",
            amenities=amenities, description=row.get("description") or "",
            status=row.get("status") or "active")
        db.add(obj); created += 1
    db.commit()
    return created
