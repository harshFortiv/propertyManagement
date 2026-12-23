import hashlib
import hmac
import json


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


def signed_post(client, path, payload, secret):
    raw = json.dumps(payload).encode()
    signature = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return client.post(
        path,
        content=raw,
        headers={
            "content-type": "application/json",
            "x-hub-signature-256": f"sha256={signature}",
        },
    )


def create_manual(client, headers, name, message="Hello"):
    response = client.post(
        "/api/leads/manual",
        headers=headers,
        json={"name": name, "phone": "919111111111", "message": message},
    )
    assert response.status_code == 200
    rows = client.get("/api/inbox/conversations", headers=headers).json()
    return next(row for row in rows if row["customer"]["name"] == name)


def test_conversation_creation_messages_read_and_status(client):
    admin_headers = login(client)
    conversation = create_manual(
        client, admin_headers, "Inbox Buyer", "Need a property"
    )
    conversation_id = conversation["id"]

    assert conversation["source_channel"] == "manual"
    assert conversation["is_read"] is False
    assert conversation["latest_message"]["sender_type"] == "customer"
    assert conversation["latest_message"]["content"] == "Need a property"

    counts = client.get("/api/inbox/unread-counts", headers=admin_headers).json()
    assert counts["all"] == 1
    assert counts["channels"]["manual"] == 1

    detail = client.get(
        f"/api/inbox/conversations/{conversation_id}", headers=admin_headers
    )
    assert detail.status_code == 200
    assert len(detail.json()["messages"]) == 1

    read = client.patch(
        f"/api/inbox/conversations/{conversation_id}/read",
        headers=admin_headers,
    )
    assert read.status_code == 200
    assert read.json()["is_read"] is True
    assert client.get(
        "/api/inbox/unread-counts", headers=admin_headers
    ).json()["all"] == 0

    status = client.patch(
        f"/api/inbox/conversations/{conversation_id}/status",
        headers=admin_headers,
        json={"status": "pending"},
    )
    assert status.status_code == 200
    assert status.json()["status"] == "pending"

    archive = client.patch(
        f"/api/inbox/conversations/{conversation_id}/archive",
        headers=admin_headers,
        json={"value": True},
    )
    assert archive.status_code == 200
    assert archive.json()["is_archived"] is True
    assert archive.json()["status"] == "archived"

    sent = client.post(
        f"/api/inbox/conversations/{conversation_id}/messages",
        headers=admin_headers,
        json={"content": "We can help"},
    )
    assert sent.status_code == 200
    assert sent.json()["sender_type"] == "agent"
    assert sent.json()["delivery_status"] == "sent"


def test_channel_filtering_and_duplicate_webhook_message(client, monkeypatch):
    monkeypatch.setenv("INSTAGRAM_APP_SECRET", "instagram-secret")
    monkeypatch.setenv("WHATSAPP_APP_SECRET", "whatsapp-secret")
    admin_headers = login(client)

    instagram = {
        "object": "instagram",
        "entry": [
            {
                "messaging": [
                    {
                        "sender": {"id": "ig-conversation-1"},
                        "message": {
                            "mid": "ig-message-1",
                            "text": "Instagram enquiry",
                        },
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
                                    "wa_id": "919222222222",
                                    "profile": {"name": "WhatsApp Buyer"},
                                }
                            ],
                            "messages": [
                                {
                                    "id": "wa-message-1",
                                    "from": "919222222222",
                                    "text": {"body": "WhatsApp enquiry"},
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
        client, "/api/webhooks/instagram", instagram, "instagram-secret"
    ).status_code == 200
    assert signed_post(
        client, "/api/webhooks/whatsapp", whatsapp, "whatsapp-secret"
    ).status_code == 200

    instagram_rows = client.get(
        "/api/inbox/conversations", headers=admin_headers, params={"channel": "instagram"}
    ).json()
    whatsapp_rows = client.get(
        "/api/inbox/conversations", headers=admin_headers, params={"channel": "whatsapp"}
    ).json()
    assert len(instagram_rows) == 1
    assert len(whatsapp_rows) == 1
    assert instagram_rows[0]["source_channel"] == "instagram"
    assert whatsapp_rows[0]["source_channel"] == "whatsapp"
    assert instagram_rows[0]["id"] != whatsapp_rows[0]["id"]

    messages = client.get(
        f"/api/inbox/conversations/{instagram_rows[0]['id']}/messages",
        headers=admin_headers,
    ).json()
    assert len(messages) == 1
    assert messages[0]["external_message_id"] == "ig-message-1"


def test_assignment_and_regular_user_restrictions(client):
    regular_headers = register_regular(client)
    admin_headers = login(client)

    regular_conversation = create_manual(client, admin_headers, "Owned Conversation")
    unassigned = create_manual(client, admin_headers, "Unassigned Conversation")

    assert client.get(
        "/api/inbox/conversations", headers=regular_headers
    ).status_code == 403
    assert client.get(
        f"/api/inbox/conversations/{unassigned['id']}",
        headers=regular_headers,
    ).status_code == 403

    regular_user_id = client.get(
        "/api/auth/me", headers=regular_headers
    ).json()["id"]
    assigned = client.patch(
        f"/api/inbox/conversations/{unassigned['id']}/assign",
        headers=admin_headers,
        json={"assigned_user_id": regular_user_id},
    )
    assert assigned.status_code == 200
    assert assigned.json()["assigned_user_id"] == regular_user_id

    assert client.get(
        "/api/inbox/conversations", headers=regular_headers
    ).status_code == 403
    assert client.patch(
        f"/api/inbox/conversations/{regular_conversation['id']}/assign",
        headers=regular_headers,
        json={"assigned_user_id": regular_user_id},
    ).status_code == 403

    admin_rows = client.get(
        "/api/inbox/conversations", headers=admin_headers
    ).json()
    assert {row["id"] for row in admin_rows} >= {
        regular_conversation["id"],
        unassigned["id"],
    }


def test_outbound_failure_is_recorded_and_retryable(client, monkeypatch):
    monkeypatch.setenv("WHATSAPP_APP_SECRET", "whatsapp-secret")
    monkeypatch.delenv("WHATSAPP_ACCESS_TOKEN", raising=False)
    monkeypatch.delenv("WHATSAPP_PHONE_NUMBER_ID", raising=False)
    whatsapp = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "contacts": [
                                {
                                    "wa_id": "919333333333",
                                    "profile": {"name": "Failed Reply Buyer"},
                                }
                            ],
                            "messages": [
                                {
                                    "id": "wa-message-2",
                                    "from": "919333333333",
                                    "text": {"body": "Hello"},
                                }
                            ],
                        }
                    }
                ]
            }
        ],
    }
    assert signed_post(
        client, "/api/webhooks/whatsapp", whatsapp, "whatsapp-secret"
    ).status_code == 200
    admin_headers = login(client)
    rows = client.get(
        "/api/inbox/conversations",
        headers=admin_headers,
        params={"channel": "whatsapp"},
    ).json()
    conversation_id = rows[0]["id"]

    failed = client.post(
        f"/api/inbox/conversations/{conversation_id}/messages",
        headers=admin_headers,
        json={"content": "Reply"},
    )
    assert failed.status_code == 503
    messages = client.get(
        f"/api/inbox/conversations/{conversation_id}/messages",
        headers=admin_headers,
    ).json()
    assert len(messages) == 2
    assert messages[-1]["delivery_status"] == "failed"
    assert messages[-1]["sender_type"] == "agent"


def test_regular_user_is_denied_inbox_analytics_and_integrations(client):
    regular_headers = register_regular(client)
    admin_headers = login(client)
    conversation = create_manual(client, admin_headers, "Restricted Buyer")

    assert client.get(
        "/api/inbox/conversations", headers=regular_headers
    ).status_code == 403
    assert client.get(
        f"/api/inbox/conversations/{conversation['id']}/messages",
        headers=regular_headers,
    ).status_code == 403
    assert client.post(
        f"/api/inbox/conversations/{conversation['id']}/messages",
        headers=regular_headers,
        json={"content": "Forbidden reply"},
    ).status_code == 403
    assert client.get(
        "/api/leads/analytics", headers=regular_headers
    ).status_code == 403
    assert client.get(
        "/api/integrations/status", headers=regular_headers
    ).status_code == 403
    assert client.get(
        "/api/integrations/status", headers=admin_headers
    ).status_code == 200

    regular_token = regular_headers["Authorization"].split(" ", 1)[1]
    assert client.get(
        "/api/inbox/events", params={"token": regular_token}
    ).status_code == 403
