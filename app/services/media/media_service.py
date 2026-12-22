from uuid import uuid4

from app.services.media.image_validator import validate_image
from app.services.media.video_validator import validate_video


IMAGE_LIMIT = 15
VIDEO_LIMIT = 3
IMAGE_MAX_SIZE = 10 * 1024 * 1024
VIDEO_MAX_SIZE = 100 * 1024 * 1024


class MediaService:
    def __init__(self, storage):
        self.storage = storage

    def validate_and_store(self, upload, media_type: str):
        name = upload.filename or ""
        content = upload.file.read()
        if not content:
            raise ValueError("Empty files are not allowed")
        if media_type == "image":
            if len(content) > IMAGE_MAX_SIZE:
                raise ValueError("Image exceeds 10 MB limit")
            mime = validate_image(content, name, upload.content_type)
            folder = "images"
            extension = "." + name.rsplit(".", 1)[-1].lower()
        else:
            if len(content) > VIDEO_MAX_SIZE:
                raise ValueError("Video exceeds 100 MB limit")
            mime = validate_video(content, name, upload.content_type)
            folder = "videos"
            extension = "." + name.rsplit(".", 1)[-1].lower()
        file_name = f"{uuid4().hex}{extension}"
        storage_key = self.storage.put(media_type, file_name, content)
        return file_name, storage_key, mime, len(content)
