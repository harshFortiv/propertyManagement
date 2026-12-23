from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Lead(Base):
    __tablename__ = "leads"
    __table_args__ = (
        CheckConstraint(
            "source_channel IN ('instagram', 'whatsapp', 'facebook', 'website', 'manual', 'other')",
            name="ck_leads_source_channel",
        ),
        CheckConstraint(
            "status IN ('new', 'contacted', 'interested', 'converted')",
            name="ck_leads_status",
        ),
        UniqueConstraint(
            "source_channel",
            "external_lead_id",
            name="uq_leads_source_channel_external_lead_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(180), default="")
    phone: Mapped[str] = mapped_column(String(30), default="")
    source_channel: Mapped[str] = mapped_column(String(20), default="website", index=True)
    external_lead_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_campaign: Mapped[str] = mapped_column(String(255), default="")
    source_ad_id: Mapped[str] = mapped_column(String(255), default="")
    message: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(20), default="new", index=True)
    assigned_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    budget_min: Mapped[float] = mapped_column(Float, default=0)
    budget_max: Mapped[float] = mapped_column(Float)
    location: Mapped[str] = mapped_column(String(120), default="")
    bhk: Mapped[int] = mapped_column(default=2)
    min_area: Mapped[int] = mapped_column(default=0)
    property_type: Mapped[str] = mapped_column(String(40), default="")
    possession: Mapped[str] = mapped_column(String(20), default="")
    amenities: Mapped[str] = mapped_column(Text, default="")

    assigned_user = relationship(
        "User", back_populates="assigned_leads", foreign_keys=[assigned_user_id]
    )
    activities = relationship(
        "LeadActivity",
        back_populates="lead",
        cascade="all, delete-orphan",
        order_by="LeadActivity.created_at",
    )
    conversations = relationship(
        "Conversation",
        back_populates="lead",
        cascade="all, delete-orphan",
        order_by="Conversation.last_message_at",
    )
