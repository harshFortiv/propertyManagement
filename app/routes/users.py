from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.property import Property
from app.models.user import User
from app.routes.auth import super_admin_required
from app.services.auth.password_service import hash_password


router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("")
def list_users(db: Session = Depends(get_db), admin: User = Depends(super_admin_required)):
    users = db.query(User).order_by(User.id).all()
    return [{"id": u.id, "full_name": u.full_name, "email": u.email, "phone_number": u.phone_number,
             "role": u.role, "is_active": u.is_active, "created_at": u.created_at, "last_login": u.last_login,
             "property_count": db.query(Property).filter(Property.owner_id == u.id).count()} for u in users]


@router.get("/me")
def own_profile(user: User = Depends(__import__("app.routes.auth", fromlist=["bearer_user"]).bearer_user)):
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "phone_number": user.phone_number,
            "role": user.role, "is_active": user.is_active, "created_at": user.created_at, "last_login": user.last_login}


@router.get("/{user_id}")
def user_detail(user_id: int, db: Session = Depends(get_db), admin: User = Depends(super_admin_required)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "phone_number": user.phone_number,
            "role": user.role, "is_active": user.is_active, "created_at": user.created_at, "last_login": user.last_login}


@router.patch("/{user_id}/status")
def status(user_id: int, payload: dict, db: Session = Depends(get_db), admin: User = Depends(super_admin_required)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    if "is_active" not in payload:
        raise HTTPException(422, "is_active is required")
    if user.role == "super_admin" and payload["is_active"] is False:
        active_admins = db.query(User).filter(User.role == "super_admin", User.is_active == True).count()
        if active_admins <= 1:
            raise HTTPException(400, "Cannot deactivate final active Super Admin")
    user.is_active = bool(payload["is_active"])
    db.commit()
    return {"id": user.id, "is_active": user.is_active}


@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), admin: User = Depends(super_admin_required)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    if user.role == "super_admin":
        raise HTTPException(400, "Super Admin cannot be deleted")
    db.query(Property).filter(Property.owner_id == user_id).update({Property.owner_id: None})
    db.delete(user)
    db.commit()
    return {"deleted": user_id}


@router.post("/{user_id}/password-reset")
def admin_password_reset(user_id: int, payload: dict, db: Session = Depends(get_db), admin: User = Depends(super_admin_required)):
    new_password = payload.get("new_password")
    if not isinstance(new_password, str) or len(new_password) < 8 or len(new_password) > 128:
        raise HTTPException(422, "new_password must be 8 to 128 characters")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    user.hashed_password = hash_password(new_password)
    db.commit()
    return {"status": "password_reset", "user_id": user_id}
