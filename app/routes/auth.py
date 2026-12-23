from datetime import datetime
import time
import logging

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import (
    PasswordChange,
    ProfileUpdate,
    RefreshRequest,
    UserCreate,
    UserLogin,
)
from app.services.auth.password_service import hash_password, verify_password
from app.services.auth.token_service import create_token, decode_token
from app.schemas.user import normalize_phone


router = APIRouter(prefix="/api/auth", tags=["authentication"])
login_attempts: dict[str, list[float]] = {}
logger = logging.getLogger("fortiv.auth")


def bearer_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_token(token, "access")
        user_id = int(payload["sub"])
    except (ValueError, KeyError, TypeError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive or unknown account")
    return user


def require_super_admin(user: User = Depends(bearer_user)):
    if user.role != "super_admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Super Admin access required")
    return user


def super_admin_required(user: User = Depends(bearer_user)):
    return require_super_admin(user)


@router.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "Email is already registered")
    if db.query(User).filter(User.phone_number == payload.phone_number).first():
        raise HTTPException(409, "Phone number is already registered")
    user = User(full_name=payload.full_name, email=email, phone_number=payload.phone_number,
                hashed_password=hash_password(payload.password), role="user", is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "phone_number": user.phone_number, "role": user.role}


@router.post("/login")
def login(payload: UserLogin, db: Session = Depends(get_db)):
    now = time.monotonic()
    key = payload.identifier.strip().lower()
    attempts = [timestamp for timestamp in login_attempts.get(key, []) if now - timestamp < 300]
    if len(attempts) >= 5:
        raise HTTPException(429, "Too many login attempts; try again later")
    identifier = payload.identifier.strip()
    if "@" in identifier:
        user = db.query(User).filter(User.email == identifier.lower()).first()
        if user and not verify_password(payload.password, user.hashed_password):
            logger.warning("Authentication failed: incorrect password for user_id=%s", user.id)
            attempts.append(now)
            login_attempts[key] = attempts
            raise HTTPException(401, "Invalid credentials")
    else:
        phone = normalize_phone(identifier)
        candidates = [phone, phone.lstrip("+"), identifier.strip()]
        if phone.startswith("+91") and len(phone) == 13:
            candidates.append(phone[3:])
        matches = db.query(User).filter(User.phone_number.in_(list(dict.fromkeys(candidates)))).all()
        user = next((candidate for candidate in matches if verify_password(payload.password, candidate.hashed_password)), None)
        if not user:
            logger.warning("Authentication failed: unknown account or incorrect password for phone identifier")
            attempts.append(now)
            login_attempts[key] = attempts
            raise HTTPException(401, "Invalid credentials")
    if not user:
        logger.warning("Authentication failed: unknown account identifier")
        attempts.append(now)
        login_attempts[key] = attempts
        raise HTTPException(401, "Invalid credentials")
    if not user.is_active:
        logger.warning("Authentication failed: inactive account user_id=%s", user.id)
        raise HTTPException(403, "Account is inactive")
    user.last_login = datetime.utcnow()
    db.commit()
    return {
        "access_token": create_token(user.id, user.role, "access"),
        "refresh_token": create_token(user.id, user.role, "refresh"),
        "token_type": "bearer",
        "user": {"id": user.id, "full_name": user.full_name, "email": user.email, "phone_number": user.phone_number, "role": user.role},
    }


@router.post("/refresh")
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    try:
        token_payload = decode_token(payload.refresh_token, "refresh")
        user = db.query(User).filter(User.id == int(token_payload["sub"])).first()
    except (ValueError, KeyError, TypeError):
        raise HTTPException(401, "Invalid or expired refresh token")
    if not user or not user.is_active:
        raise HTTPException(401, "Inactive or unknown account")
    return {"access_token": create_token(user.id, user.role, "access"), "token_type": "bearer"}


@router.post("/logout")
def logout():
    return {"status": "logged_out"}


@router.get("/me")
def me(user: User = Depends(bearer_user)):
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "phone_number": user.phone_number,
            "role": user.role, "is_active": user.is_active, "created_at": user.created_at, "last_login": user.last_login}


@router.patch("/me")
def update_profile(
    payload: ProfileUpdate,
    user: User = Depends(bearer_user),
    db: Session = Depends(get_db),
):
    persistent_user = db.query(User).filter(User.id == user.id).first()
    if not persistent_user:
        raise HTTPException(401, "Inactive or unknown account")
    email = str(payload.email).strip().lower()
    email_owner = (
        db.query(User)
        .filter(User.email == email, User.id != persistent_user.id)
        .first()
    )
    if email_owner:
        raise HTTPException(409, "Email is already registered")
    phone_owner = (
        db.query(User)
        .filter(
            User.phone_number == payload.phone_number,
            User.id != persistent_user.id,
        )
        .first()
    )
    if phone_owner:
        raise HTTPException(409, "Phone number is already registered")

    persistent_user.full_name = payload.full_name.strip()
    persistent_user.email = email
    persistent_user.phone_number = payload.phone_number
    db.commit()
    db.refresh(persistent_user)
    return {
        "id": persistent_user.id,
        "full_name": persistent_user.full_name,
        "email": persistent_user.email,
        "phone_number": persistent_user.phone_number,
        "role": persistent_user.role,
    }


@router.put("/change-password")
def change_password(payload: PasswordChange, user: User = Depends(bearer_user), db: Session = Depends(get_db)):
    if not verify_password(payload.current_password, user.hashed_password):
        raise HTTPException(400, "Current password is incorrect")
    user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return {"status": "password_changed"}
