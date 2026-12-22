import io


IMAGE_SIGNATURES = {
    "jpeg": (b"\xff\xd8\xff", ".jpg"),
    "png": (b"\x89PNG\r\n\x1a\n", ".png"),
    "webp": (b"RIFF", ".webp"),
}


def validate_image(content: bytes, filename: str, claimed_mime: str | None):
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError("Unsupported image format")
    mime_ok = (claimed_mime or "").lower() in {"image/jpeg", "image/png", "image/webp"}
    if not mime_ok:
        raise ValueError("Invalid image MIME type")
    if content.startswith(b"\xff\xd8\xff") and ext in {".jpg", ".jpeg"}:
        return "image/jpeg"
    if content.startswith(b"\x89PNG\r\n\x1a\n") and ext == ".png":
        return "image/png"
    if len(content) >= 12 and content.startswith(b"RIFF") and content[8:12] == b"WEBP" and ext == ".webp":
        return "image/webp"
    raise ValueError("Invalid image file contents")
