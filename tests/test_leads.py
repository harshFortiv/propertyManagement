import hashlib
import hmac


def signed_post(client, path, payload, secret):
    raw = __import__("json").dumps(payload).encode()
    signature = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return client.post(
        path,
        content=raw,
        headers={
            "content-type": "application/json",
            "x-hub-signature-256": f"sha256={signature}",
        },
    )


def login(client, identifier="admin@test.local", password="Password1!"):
    response = client.post(
        "/api/auth/login",
        json={"identifier": identifier, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def register_regular(client):
    assert client.post(
        "/api/auth/register",
        json={
            "full_name": "Regular User",
            "email": "regular@example.com",
            "phone_number": "+919876543210",
            "password": "StrongPass1!",
        },
    ).status_code == 200
    return login(client, "regular@example.com", "StrongPass1!")


def test_instagram_whatsapp_and_channel_filtering(client, monkeypatch):
    monkeypatch.setenv("INSTAGRAM_APP_SECRET", "instagram-secret")
    monkeypatch.setenv("WHATSAPP_APP_SECRET", "whatsapp-secret")

    instagram = {
        "object": "instagram",
        "entry": [
            {
                "messaging": [
                    {
                        "sender": {"id": "ig-123"},
                        "message": {"mid": "ig-message-1", "text": "Need a 2 BHK"},
                    }
                ]
            }
        ],
    }
    whatsapp = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "contacts": [
                                {
                                    "wa_id": "919111111111",
                                    "profile": {"name": "WhatsApp Buyer"},
                                }
                            ],
                            "messages": [
                                {
                                    "id": "wa-message-1",
                                    "from": "919111111111",
                                    "text": {"body": "Interested in a property"},
                                }
                            ],
                        }
                    }
                ]
            }
        ],
    }

    assert signed_post(
        client, "/api/webhooks/instagram", instagram, "instagram-secret"
    ).status_code == 200
    assert signed_post(
        client, "/api/webhooks/whatsapp", whatsapp, "whatsapp-secret"
    ).status_code == 200

    instagram_rows = client.get("/api/leads/channel/instagram").json()
    whatsapp_rows = client.get("/api/leads/channel/whatsapp").json()
    assert [row["source_channel"] for row in instagram_rows] == ["instagram"]
    assert [row["source_channel"] for row in whatsapp_rows] == ["whatsapp"]
    assert instagram_rows[0]["external_lead_id"] == "ig-message-1"
    assert whatsapp_rows[0]["external_lead_id"] == "wa-message-1"


def test_facebook_lead_creation_and_duplicate_prevention(client, monkeypatch):
    monkeypatch.setenv("FACEBOOK_APP_SECRET", "facebook-secret")
    monkeypatch.setenv("FACEBOOK_ACCESS_TOKEN", "facebook-token")
    monkeypatch.setenv("FACEBOOK_GRAPH_API_VERSION", "v21.0")

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "field_data": [
                    {"name": "full_name", "values": ["Facebook Buyer"]},
                    {"name": "email", "values": ["facebook@example.com"]},
                    {"name": "phone_number", "values": ["919222222222"]},
                ],
                "ad_id": "ad-1",
            }

    monkeypatch.setattr(
        "app.integrations.facebook.service.httpx.get",
        lambda *args, **kwargs: Response(),
    )
    payload = {
        "object": "page",
        "entry": [
            {
                "changes": [
                    {
                        "field": "leadgen",
                        "value": {"leadgen_id": "facebook-lead-1", "ad_id": "ad-1"},
                    }
                ]
            }
        ],
    }
    first = signed_post(
        client, "/api/webhooks/facebook", payload, "facebook-secret"
    )
    duplicate = signed_post(
        client, "/api/webhooks/facebook", payload, "facebook-secret"
    )
    assert first.status_code == 200
    assert first.json()["created"] == 1
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicates"] == 1
    rows = client.get("/api/leads/channel/facebook").json()
    assert len(rows) == 1
    assert rows[0]["source_channel"] == "facebook"
    assert rows[0]["external_lead_id"] == "facebook-lead-1"


def test_website_manual_cross_channel_phone_and_analytics(client, monkeypatch):
    monkeypatch.setenv("INSTAGRAM_APP_SECRET", "instagram-secret")
    monkeypatch.setenv("WHATSAPP_APP_SECRET", "whatsapp-secret")

    website = client.post(
        "/api/recommendations",
        json={
            "preferences": {
                "location": "Mumbai",
                "budget_min": 0,
                "budget_max": 10000000,
                "bhk": 2,
                "min_area": 700,
                "property_type": "Apartment",
                "possession": "",
                "amenities": [],
            },
            "lead": {
                "name": "Website Buyer",
                "email": "same@example.com",
                "phone": "919333333333",
            },
        },
    )
    assert website.status_code == 200
    assert website.json()["lead_id"] is not None

    admin = login(client)
    manual = client.post(
        "/api/leads/manual",
        headers=admin,
        json={
            "name": "Manual Buyer",
            "email": "same@example.com",
            "phone": "919333333333",
            "message": "Manual enquiry",
        },
    )
    assert manual.status_code == 200

    instagram = {
        "object": "instagram",
        "entry": [
            {
                "messaging": [
                    {
                        "sender": {"id": "ig-456"},
                        "message": {
                            "mid": "ig-message-2",
                            "text": "919333333333",
                        },
                    }
                ]
            }
        ],
    }
    assert signed_post(
        client, "/api/webhooks/instagram", instagram, "instagram-secret"
    ).status_code == 200

    rows = client.get("/api/leads").json()
    assert len([row for row in rows if row["phone"] == "919333333333"]) == 2
    assert {row["source_channel"] for row in rows} >= {"website", "manual", "instagram"}
    assert client.get("/api/leads/channel/manual").json()[0]["source_channel"] == "manual"
    assert client.get("/api/leads/channel/website").json()[0]["source_channel"] == "website"

    instagram_id = client.get("/api/leads/channel/instagram").json()[0]["id"]
    status = client.patch(
        f"/api/leads/{instagram_id}/status",
        headers=admin,
        json={"status": "converted"},
    )
    assert status.status_code == 200
    analytics = client.get("/api/leads/analytics/instagram").json()
    assert analytics["total"] == 1
    assert analytics["converted"] == 1
    assert analytics["conversion_percentage"] == 100


def test_assignment_user_restrictions_and_super_admin(client):
    regular_headers = register_regular(client)
    admin_headers = login(client)

    unassigned = client.post(
        "/api/leads/manual",
        headers=admin_headers,
        json={"name": "Unassigned Buyer", "phone": "919444444444"},
    )
    assert unassigned.status_code == 200
    unassigned_id = unassigned.json()["id"]

    regular_owned = client.post(
        "/api/leads/manual",
        headers=admin_headers,
        json={"name": "Owned Buyer", "phone": "919555555555"},
    )
    assert regular_owned.status_code == 200
    regular_owned_id = regular_owned.json()["id"]

    assert client.get("/api/leads", headers=regular_headers).status_code == 403
    assert client.get(
        f"/api/leads/{unassigned_id}", headers=regular_headers
    ).status_code == 403

    regular_user_id = client.get(
        "/api/auth/me", headers=regular_headers
    ).json()["id"]
    assigned = client.patch(
        f"/api/leads/{unassigned_id}/assign",
        headers=admin_headers,
        json={"assigned_user_id": regular_user_id},
    )
    assert assigned.status_code == 200
    assert assigned.json()["assigned_user_id"] == regular_user_id

    assert client.get("/api/leads", headers=regular_headers).status_code == 403
    assert client.patch(
        f"/api/leads/{regular_owned_id}/assign",
        headers=admin_headers,
        json={"assigned_user_id": regular_user_id},
    ).status_code == 200

    admin_rows = client.get("/api/leads", headers=admin_headers).json()
    assert {row["id"] for row in admin_rows} >= {
        regular_owned_id,
        unassigned_id,
    }


def test_invalid_webhook_signature(client, monkeypatch):
    monkeypatch.setenv("INSTAGRAM_APP_SECRET", "instagram-secret")
    payload = {
        "object": "instagram",
        "entry": [
            {
                "messaging": [
                    {
                        "sender": {"id": "ig-789"},
                        "message": {"mid": "ig-message-3", "text": "Hello"},
                    }
                ]
            }
        ],
    }
    response = client.post(
        "/api/webhooks/instagram",
        json=payload,
        headers={"x-hub-signature-256": "sha256=invalid"},
    )
    assert response.status_code == 403
