import os, tempfile, pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db.session import Base, get_db
from app.main import app
from app.routes.auth import bearer_user
from app.models.user import User
from app.services.auth.password_service import hash_password
from fastapi import Header
from app.services.auth.token_service import decode_token

@pytest.fixture()
def client():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    TestingSession=sessionmaker(bind=engine,autoflush=False,autocommit=False)
    Base.metadata.create_all(bind=engine)
    db=TestingSession()
    admin=User(full_name="Test Admin",email="admin@test.local",phone_number="+919999999999",
               hashed_password=hash_password("Password1!"),role="super_admin",is_active=True)
    db.add(admin); db.commit(); db.refresh(admin); db.close()
    def override():
        db=TestingSession()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db]=override
    def override_bearer(authorization: str | None = Header(default=None)):
        db=TestingSession()
        try:
            if authorization and authorization.lower().startswith("bearer "):
                try:
                    payload=decode_token(authorization.split(" ",1)[1],"access")
                    user=db.query(User).filter(User.id==int(payload["sub"])).first()
                    if user: return user
                except (ValueError,KeyError,TypeError): pass
            return db.query(User).filter(User.role=="super_admin").first()
        finally: db.close()
    app.dependency_overrides[bearer_user]=override_bearer
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
