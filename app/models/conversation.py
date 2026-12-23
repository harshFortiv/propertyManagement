from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Conversation(Base):
    __tablename__ = "conversations"
    __table_args__ = (
        CheckConstraint(
            "source_channel IN ('instagram', 'whatsapp', 'facebook', 'website', 'manual', 'other')",
            name="ck_conversations_source_channel",
        ),
        CheckConstraint(
            "status IN ('open', 'pending', 'resolved', 'archived')",
            name="ck_conversations_status",
        ),
        UniqueConstraint(
            "source_channel",
            "external_conversation_id",
            name="uq_conversations_channel_external_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    lead_id: Mapped[int] = mapped_column(
        ForeignKey("leads.id", ondelete="CASCADE"), index=True
    )
    source_channel: Mapped[str] = mapped_column(String(20), index=True)
    external_conversation_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    assigned_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="open", index=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    is_starred: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    last_message_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    lead = relationship("Lead", back_populates="conversations")
    assigned_user = relationship(
        "User", back_populates="assigned_conversations", foreign_keys=[assigned_user_id]
    )
    messages = relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )
