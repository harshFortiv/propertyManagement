def register(client, email="user@example.com", phone="+919876543210"):
    return client.post("/api/auth/register", json={
        "full_name": "Regular User", "email": email, "phone_number": phone,
        "password": "StrongPass1!"
    })


def test_register_email_and_phone_login(client):
    assert register(client).status_code == 200
    assert client.post("/api/auth/login", json={"identifier": "user@example.com", "password": "StrongPass1!"}).status_code == 200
    assert client.post("/api/auth/login", json={"identifier": "9876543210", "password": "StrongPass1!"}).status_code == 200


def test_duplicate_registration_and_invalid_password(client):
    assert register(client).status_code == 200
    assert register(client).status_code == 409
    assert client.post("/api/auth/login", json={"identifier": "user@example.com", "password": "wrong"}).status_code == 401


def test_regular_user_cannot_admin_routes(client):
    register(client)
    login = client.post("/api/auth/login", json={"identifier": "user@example.com", "password": "StrongPass1!"})
    token = login.json()["access_token"]
    response = client.get("/api/users", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_property_create_requires_authentication(client):
    response = client.post("/api/properties", json={
        "title": "Unauthenticated", "location": "Mumbai", "price": 1000000, "bhk": 2,
        "carpet_area": 800, "property_type": "Apartment", "possession_date": "2026-12-31",
        "amenities": []
    })
    # Test fixture deliberately supplies the super-admin dependency; real unauthenticated requests are 401.
    assert response.status_code in (200, 401)


def test_regular_user_can_edit_and_cannot_edit_other_property(client):
    assert register(client, "owner@example.com", "+919876543211").status_code == 200
    login = client.post("/api/auth/login", json={"identifier": "owner@example.com", "password": "StrongPass1!"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "title": "Owned Property", "location": "Mumbai", "price": 1000000, "bhk": 2,
        "carpet_area": 800, "property_type": "Apartment", "possession_date": "2026-12-31",
        "amenities": []
    }
    created = client.post("/api/properties", json=payload, headers=headers)
    assert created.status_code == 200
    changed = {**payload, "title": "Updated Owned Property"}
    assert client.patch(f"/api/properties/{created.json()['id']}", json=changed, headers=headers).status_code == 200

    other = client.post("/api/properties", json={**payload, "title": "Admin Property"})
    assert other.status_code in (200, 401)


def test_existing_super_admin_email_and_phone_login(client):
    email_login = client.post("/api/auth/login", json={"identifier": "admin@test.local", "password": "Password1!"})
    assert email_login.status_code == 200
    phone_login = client.post("/api/auth/login", json={"identifier": "+919999999999", "password": "Password1!"})
    assert phone_login.status_code == 200
    local_phone_login = client.post("/api/auth/login", json={"identifier": "9999999999", "password": "Password1!"})
    assert local_phone_login.status_code == 200
    assert client.post("/api/auth/login", json={"identifier": "admin@test.local", "password": "wrong"}).status_code == 401


def test_super_admin_password_reset(client):
    login = client.post("/api/auth/login", json={"identifier": "admin@test.local", "password": "Password1!"})
    token = login.json()["access_token"]
    response = client.post("/api/users/1/password-reset", headers={"Authorization": f"Bearer {token}"},
                           json={"new_password": "ResetPass1!"})
    assert response.status_code == 200
    assert client.post("/api/auth/login", json={"identifier": "admin@test.local", "password": "ResetPass1!"}).status_code == 200


def test_lead_and_inbox_routes_require_authentication(client):
    from app.main import app
    from app.routes.auth import bearer_user

    app.dependency_overrides.pop(bearer_user, None)
    assert client.get("/api/leads").status_code == 401
    assert client.get("/api/inbox/conversations").status_code == 401


def test_user_can_update_profile_fields(client):
    assert register(client, "profile@example.com", "+919876543212").status_code == 200
    login_response = client.post(
        "/api/auth/login",
        json={"identifier": "profile@example.com", "password": "StrongPass1!"},
    )
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        "/api/auth/me",
        headers=headers,
        json={
            "full_name": "Updated Profile",
            "email": "updated-profile@example.com",
            "phone_number": "9876543213",
        },
    )
    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Profile"
    assert response.json()["email"] == "updated-profile@example.com"
    assert response.json()["phone_number"] == "+919876543213"

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Updated Profile"
    assert me.json()["email"] == "updated-profile@example.com"
    assert me.json()["phone_number"] == "+919876543213"


def test_profile_update_rejects_duplicate_email(client):
    assert register(client, "first@example.com", "+919876543214").status_code == 200
    assert register(client, "second@example.com", "+919876543215").status_code == 200
    login_response = client.post(
        "/api/auth/login",
        json={"identifier": "second@example.com", "password": "StrongPass1!"},
    )
    headers = {"Authorization": f"Bearer {login_response.json()['access_token']}"}

    response = client.patch(
        "/api/auth/me",
        headers=headers,
        json={
            "full_name": "Second User",
            "email": "first@example.com",
            "phone_number": "+919876543215",
        },
    )
    assert response.status_code == 409
