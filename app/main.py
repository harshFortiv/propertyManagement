from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import APP_NAME
from app.db.session import Base, engine, SessionLocal
from app.models import Property, Lead, User, PropertyMedia
from app.routes.api import router as api_router
from app.routes.pages import router as pages_router
from app.routes.media import router as media_router
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.services.auth.password_service import hash_password
import os
import logging
from sqlalchemy import inspect, text
from app.schemas.user import normalize_phone


logger = logging.getLogger("fortiv.bootstrap")


inspector = inspect(engine)
if "properties" in inspector.get_table_names() and "owner_id" not in [c["name"] for c in inspector.get_columns("properties")]:
    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE properties ADD COLUMN owner_id INTEGER"))

Base.metadata.create_all(bind=engine)
app = FastAPI(title=APP_NAME, version="1.0.0", description="Buyer-to-property matching and lead workflow")
app.add_middleware(CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173").split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"])
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(pages_router)
app.include_router(api_router)
app.include_router(media_router)
app.include_router(auth_router)
app.include_router(users_router)


@app.on_event("startup")
def bootstrap_super_admin():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.role == "super_admin").first()
        if not admin:
            name = os.getenv("SUPERADMIN_NAME")
            email = os.getenv("SUPERADMIN_EMAIL")
            phone = os.getenv("SUPERADMIN_PHONE")
            password = os.getenv("SUPERADMIN_PASSWORD")
            if name and email and phone and password:
                admin = User(full_name=name, email=email.strip().lower(), phone_number=normalize_phone(phone),
                             hashed_password=hash_password(password), role="super_admin",
                             is_active=True, is_verified=True)
                db.add(admin)
                db.commit()
                db.refresh(admin)
                logger.info("Super Admin bootstrap account created for email=%s", admin.email)
        elif admin:
            canonical_phone = normalize_phone(admin.phone_number)
            if canonical_phone != admin.phone_number:
                collision = db.query(User).filter(User.phone_number == canonical_phone, User.id != admin.id).first()
                if collision:
                    logger.warning(
                        "Super Admin phone normalization skipped: canonical phone is also assigned to user_id=%s",
                        collision.id,
                    )
                else:
                    admin.phone_number = canonical_phone
                    db.commit()
                    logger.info("Normalized existing Super Admin phone number")
            logger.info("Existing Super Admin account found (id=%s, email=%s); bootstrap variables are not applied automatically", admin.id, admin.email)

        if admin:
            reset_requested = os.getenv("SUPERADMIN_PASSWORD_RESET", "").lower() in {"1", "true", "yes"}
            reset_password = os.getenv("SUPERADMIN_PASSWORD")
            if reset_requested:
                if reset_password:
                    admin.hashed_password = hash_password(reset_password)
                    db.commit()
                    logger.warning("Super Admin password reset from controlled environment variable")
                else:
                    logger.error("Super Admin password reset requested but SUPERADMIN_PASSWORD is not set")
        if admin:
            db.query(Property).filter(Property.owner_id.is_(None)).update({Property.owner_id: admin.id})
            db.commit()
    finally:
        db.close()
