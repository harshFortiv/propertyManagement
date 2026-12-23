from pydantic import BaseModel, Field


class ConversationStatusUpdate(BaseModel):
    status: str


class ConversationAssignmentUpdate(BaseModel):
    assigned_user_id: int


class ConversationToggle(BaseModel):
    value: bool


class MessageCreate(BaseModel):
    content: str = Field(default="", max_length=10000)
    message_type: str = Field(default="text", pattern="^(text|image|video|file)$")
    attachment_url: str | None = Field(default=None, max_length=1000)
    retry_message_id: int | None = None
