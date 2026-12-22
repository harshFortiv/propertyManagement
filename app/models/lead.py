from sqlalchemy import String, Float, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class Lead(Base):
    __tablename__ = "leads"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(180), default="")
    phone: Mapped[str] = mapped_column(String(30), default="")
    budget_min: Mapped[float] = mapped_column(Float, default=0)
    budget_max: Mapped[float] = mapped_column(Float)
    location: Mapped[str] = mapped_column(String(120), default="")
    bhk: Mapped[int] = mapped_column(default=2)
    min_area: Mapped[int] = mapped_column(default=0)
    property_type: Mapped[str] = mapped_column(String(40), default="")
    possession: Mapped[str] = mapped_column(String(20), default="")
    amenities: Mapped[str] = mapped_column(Text, default="")
