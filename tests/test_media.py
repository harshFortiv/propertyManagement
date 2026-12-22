import io

from app.routes import media as media_routes
from app.services.media.media_service import MediaService
from app.services.media.storage_service import LocalStorageService


PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 40
WEBM = b"\x1a\x45\xdf\xa3" + b"\x00" * 40


def property_id(client):
    response = client.post("/api/properties", json={
        "title": "Media Test Property", "location": "Test City", "price": 1000000,
        "bhk": 2, "carpet_area": 800, "property_type": "Apartment",
        "possession_date": "2026-12-31", "amenities": [], "description": ""
    })
    assert response.status_code == 200
    return response.json()["id"]


def configure_temp_storage(tmp_path):
    storage = LocalStorageService(tmp_path)
    media_routes.storage = storage
    media_routes.media_service = MediaService(storage)


def test_valid_image_upload_and_list(client, tmp_path):
    configure_temp_storage(tmp_path)
    pid = property_id(client)
    response = client.post(f"/api/properties/{pid}/media", files=[("files", ("x.png", io.BytesIO(PNG), "image/png"))])
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert client.get(f"/api/properties/{pid}/media").json()[0]["media_type"] == "image"


def test_valid_video_upload(client, tmp_path):
    configure_temp_storage(tmp_path)
    pid = property_id(client)
    response = client.post(f"/api/properties/{pid}/media", files=[("files", ("clip.webm", io.BytesIO(WEBM), "video/webm"))])
    assert response.status_code == 200
    assert response.json()[0]["media_type"] == "video"


def test_reject_unsupported_and_invalid_content(client, tmp_path):
    configure_temp_storage(tmp_path)
    pid = property_id(client)
    assert client.post(f"/api/properties/{pid}/media", files=[("files", ("x.gif", io.BytesIO(b"GIF89"), "image/gif"))]).status_code == 400
    assert client.post(f"/api/properties/{pid}/media", files=[("files", ("x.png", io.BytesIO(b"not png"), "image/png"))]).status_code == 400


def test_primary_delete_reorder_and_property_mismatch(client, tmp_path):
    configure_temp_storage(tmp_path)
    pid = property_id(client)
    uploaded = client.post(f"/api/properties/{pid}/media", files=[
        ("files", ("a.png", io.BytesIO(PNG), "image/png")),
        ("files", ("b.png", io.BytesIO(PNG), "image/png")),
    ])
    assert uploaded.status_code == 200
    ids = [item["id"] for item in uploaded.json()]
    assert client.patch(f"/api/properties/{pid}/media/{ids[1]}/primary").status_code == 200
    assert client.patch(f"/api/properties/{pid}/media/reorder", json={"ids": list(reversed(ids))}).status_code == 200
    assert client.delete(f"/api/properties/{pid}/media/{ids[0]}").status_code == 200
    assert client.delete(f"/api/properties/{pid + 1}/media/{ids[1]}").status_code == 404


def test_upload_nonexistent_property(client, tmp_path):
    configure_temp_storage(tmp_path)
    response = client.post("/api/properties/999/media", files=[("files", ("x.png", io.BytesIO(PNG), "image/png"))])
    assert response.status_code == 404
