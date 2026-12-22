from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.config import PROPERTY_MEDIA_ROOT
from app.db.session import get_db
from app.models.property import Property
from app.models.property_media import PropertyMedia
from app.services.media.media_service import IMAGE_LIMIT, VIDEO_LIMIT, MediaService
from app.services.media.storage_service import LocalStorageService
from app.routes.auth import bearer_user
from app.models.user import User

router = APIRouter(prefix="/api")
storage = LocalStorageService(PROPERTY_MEDIA_ROOT)
media_service = MediaService(storage)


def media_dict(row: PropertyMedia) -> dict:
    return {
        "id": row.id, "property_id": row.property_id, "file_name": row.file_name,
        "original_file_name": row.original_file_name, "media_type": row.media_type,
        "mime_type": row.mime_type, "file_size": row.file_size,
        "is_primary": row.is_primary, "display_order": row.display_order,
        "created_at": row.created_at, "file_url": f"/api/media/{row.id}/file",
    }


def get_property(db: Session, property_id: int):
    prop = db.query(Property).filter(Property.id == property_id).first()
    if not prop:
        raise HTTPException(404, "Property not found")
    return prop


@router.post("/properties/{property_id}/media")
async def upload_media(property_id: int, files: list[UploadFile] = File(...), db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    prop = get_property(db, property_id)
    if user.role != "super_admin" and prop.owner_id != user.id:
        raise HTTPException(403, "You can manage media only for your own properties")
    existing = db.query(PropertyMedia).filter(PropertyMedia.property_id == property_id).all()
    image_count = sum(m.media_type == "image" for m in existing)
    video_count = sum(m.media_type == "video" for m in existing)
    new_images = sum((f.filename or "").lower().rsplit(".", 1)[-1] in {"jpg", "jpeg", "png", "webp"} for f in files)
    new_videos = sum((f.filename or "").lower().rsplit(".", 1)[-1] in {"mp4", "webm", "mov"} for f in files)
    if image_count + new_images > IMAGE_LIMIT:
        raise HTTPException(400, f"Maximum {IMAGE_LIMIT} images per property")
    if video_count + new_videos > VIDEO_LIMIT:
        raise HTTPException(400, f"Maximum {VIDEO_LIMIT} videos per property")

    created = []
    for upload in files:
        ext = (upload.filename or "").lower().rsplit(".", 1)[-1]
        media_type = "image" if ext in {"jpg", "jpeg", "png", "webp"} else "video" if ext in {"mp4", "webm", "mov"} else None
        if not media_type:
            raise HTTPException(400, "Unsupported media format")
        try:
            file_name, storage_key, mime, size = media_service.validate_and_store(upload, media_type)
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        row = PropertyMedia(property_id=property_id, file_name=file_name,
                            original_file_name=upload.filename or file_name, file_path=storage_key,
                            media_type=media_type, mime_type=mime, file_size=size,
                            is_primary=False, display_order=len(existing) + len(created))
        db.add(row)
        created.append(row)
    db.commit()
    for row in created:
        db.refresh(row)
    if not any(m.is_primary for m in existing) and created:
        first_image = next((m for m in created if m.media_type == "image"), None)
        if first_image:
            first_image.is_primary = True
            db.commit()
    return [media_dict(row) for row in created]


@router.get("/properties/{property_id}/media")
def list_media(property_id: int, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    get_property(db, property_id)
    rows = db.query(PropertyMedia).filter(PropertyMedia.property_id == property_id).order_by(PropertyMedia.display_order, PropertyMedia.id).all()
    return [media_dict(row) for row in rows]


@router.delete("/properties/{property_id}/media/{media_id}")
def delete_media(property_id: int, media_id: int, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    prop = get_property(db, property_id)
    if user.role != "super_admin" and prop.owner_id != user.id:
        raise HTTPException(403, "You can manage media only for your own properties")
    row = db.query(PropertyMedia).filter(PropertyMedia.id == media_id, PropertyMedia.property_id == property_id).first()
    if not row:
        raise HTTPException(404, "Media not found for property")
    storage.delete(row.file_path)
    db.delete(row)
    db.commit()
    return {"deleted": media_id}


@router.patch("/properties/{property_id}/media/{media_id}/primary")
def set_primary(property_id: int, media_id: int, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    prop = get_property(db, property_id)
    if user.role != "super_admin" and prop.owner_id != user.id:
        raise HTTPException(403, "You can manage media only for your own properties")
    row = db.query(PropertyMedia).filter(PropertyMedia.id == media_id, PropertyMedia.property_id == property_id).first()
    if not row:
        raise HTTPException(404, "Media not found for property")
    if row.media_type != "image":
        raise HTTPException(400, "Only images can be primary")
    for media in db.query(PropertyMedia).filter(PropertyMedia.property_id == property_id).all():
        media.is_primary = media.id == media_id
    db.commit()
    return media_dict(row)


class ReorderRequest(BaseModel):
    ids: list[int]


@router.patch("/properties/{property_id}/media/reorder")
def reorder_media(property_id: int, payload: ReorderRequest, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    prop = get_property(db, property_id)
    if user.role != "super_admin" and prop.owner_id != user.id:
        raise HTTPException(403, "You can manage media only for your own properties")
    rows = db.query(PropertyMedia).filter(PropertyMedia.property_id == property_id).all()
    if set(payload.ids) != {row.id for row in rows} or len(payload.ids) != len(rows):
        raise HTTPException(400, "ids must contain every media item exactly once")
    for order, media_id in enumerate(payload.ids):
        next(row for row in rows if row.id == media_id).display_order = order
    db.commit()
    return [media_dict(row) for row in sorted(rows, key=lambda r: r.display_order)]


@router.get("/media/{media_id}/file")
def serve_media(media_id: int, db: Session = Depends(get_db), user: User = Depends(bearer_user)):
    row = db.query(PropertyMedia).filter(PropertyMedia.id == media_id).first()
    if not row:
        raise HTTPException(404, "Media not found")
    try:
        path = storage.resolve(row.file_path)
    except ValueError:
        raise HTTPException(404, "Media not found")
    if not path.is_file():
        raise HTTPException(404, "Media file not found")
    return FileResponse(path, media_type=row.mime_type, filename=row.original_file_name)
