import os
from pathlib import Path


class LocalStorageService:
    def __init__(self, root: str | Path):
        self.root = Path(root)

    def put(self, media_type: str, file_name: str, content: bytes) -> str:
        folder = self.root / ("images" if media_type == "image" else "videos")
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / file_name
        path.write_bytes(content)
        if media_type == "image":
            try:
                from PIL import Image
                with Image.open(path) as image:
                    image.thumbnail((480, 480))
                    thumbnails = self.root / "thumbnails"
                    thumbnails.mkdir(parents=True, exist_ok=True)
                    image.convert("RGB").save(thumbnails / f"{Path(file_name).stem}.jpg", "JPEG", quality=85)
            except Exception:
                # The original remains valid even if optional thumbnail generation fails.
                pass
        return str(path)

    def delete(self, storage_key: str):
        path = Path(storage_key)
        if path.is_file():
            path.unlink()

    def resolve(self, storage_key: str) -> Path:
        root = self.root.resolve()
        path = (Path(storage_key).resolve())
        if path != root and root not in path.parents:
            raise ValueError("Storage path outside media root")
        return path
