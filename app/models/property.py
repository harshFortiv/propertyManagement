from sqlalchemy import String, Integer, Float, Text, Boolean
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class Property(Base):
    __tablename__ = "properties"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(180), index=True)
    location: Mapped[str] = mapped_column(String(120), index=True)
    price: Mapped[float] = mapped_column(Float, index=True)  # INR
    bhk: Mapped[int] = mapped_column(Integer, index=True)
    carpet_area: Mapped[int] = mapped_column(Integer)
    property_type: Mapped[str] = mapped_column(String(40), default="Apartment")
    possession_date: Mapped[str] = mapped_column(String(20), default="2026-12-31")
    amenities: Mapped[str] = mapped_column(Text, default="")
    description: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(20), default="active", index=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    owner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    owner = relationship("User", back_populates="properties")
    media = relationship("PropertyMedia", back_populates="property", cascade="all, delete-orphan", passive_deletes=True)

    @property
    def amenity_list(self):
        return [x.strip() for x in self.amenities.split("|") if x.strip()]
 