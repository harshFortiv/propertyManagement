from datetime import datetime
from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base


class BuyerFeedback(Base):
    __tablename__ = "buyer_feedback"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    buyer_key: Mapped[str] = mapped_column(String(180), index=True)
    property_id: Mapped[int] = mapped_column(ForeignKey("properties.id"), index=True)
    lead_id: Mapped[int | None] = mapped_column(ForeignKey("leads.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(20), index=True)
    property_type: Mapped[str] = mapped_column(String(40), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
