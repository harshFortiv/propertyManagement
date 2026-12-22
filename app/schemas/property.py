from pydantic import BaseModel, Field, ConfigDict

class PropertyCreate(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    location: str
    price: float = Field(gt=0)
    bhk: int = Field(ge=0, le=10)
    carpet_area: int = Field(gt=0)
    property_type: str = "Apartment"
    possession_date: str = "2026-12-31"
    amenities: list[str] = []
    description: str = ""
    status: str = "active"

class PropertyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    location: str
    price: float
    bhk: int
    carpet_area: int
    property_type: str
    possession_date: str
    amenities: str
    description: str
    status: str
