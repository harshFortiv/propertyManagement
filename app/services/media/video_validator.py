def validate_video(content: bytes, filename: str, claimed_mime: str | None):
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    allowed_mimes = {"video/mp4", "video/webm", "video/quicktime", "video/x-m4v"}
    if ext not in {".mp4", ".webm", ".mov"}:
        raise ValueError("Unsupported video format")
    if (claimed_mime or "").lower() not in allowed_mimes:
        raise ValueError("Invalid video MIME type")
    if ext == ".webm" and content.startswith(b"\x1a\x45\xdf\xa3"):
        return "video/webm"
    if ext in {".mp4", ".mov"} and len(content) >= 12 and content[4:8] == b"ftyp":
        major = content[8:12]
        if ext == ".mov" and major not in {b"qt  ", b"QTVL"}:
            # MOV commonly includes qt brand after ftyp; accept known ISO brands for browser MP4s too.
            pass
        return "video/mp4" if ext == ".mp4" else "video/quicktime"
    raise ValueError("Invalid video file contents")
