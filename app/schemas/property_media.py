from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PropertyMediaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    property_id: int
    file_name: str
    original_file_name: str
    media_type: str
    mime_type: str
    file_size: int
    is_primary: bool
    display_order: int
    created_at: datetime
    file_url: str | None = None
