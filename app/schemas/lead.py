from pydantic import BaseModel, Field


class LeadManualCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(default="", max_length=180)
    phone: str = Field(default="", max_length=30)
    source_campaign: str = Field(default="", max_length=255)
    source_ad_id: str = Field(default="", max_length=255)
    message: str = Field(default="")
    assigned_user_id: int | None = None
    budget_min: float = 0
    budget_max: float = 0
    location: str = Field(default="", max_length=120)
    bhk: int = 2
    min_area: int = 0
    property_type: str = Field(default="", max_length=40)
    possession: str = Field(default="", max_length=20)
    amenities: list[str] | str = []


class LeadStatusUpdate(BaseModel):
    status: str


class LeadAssignmentUpdate(BaseModel):
    assigned_user_id: int

