from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (
        CheckConstraint(
            "sender_type IN ('customer', 'agent', 'system')",
            name="ck_messages_sender_type",
        ),
        CheckConstraint(
            "delivery_status IN ('pending', 'sent', 'delivered', 'read', 'failed')",
            name="ck_messages_delivery_status",
        ),
        UniqueConstraint(
            "conversation_id",
            "external_message_id",
            name="uq_messages_conversation_external_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    conversation_id: Mapped[int] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), index=True
    )
    external_message_id: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )
    sender_type: Mapped[str] = mapped_column(String(20), index=True)
    sender_name: Mapped[str] = mapped_column(String(180), default="")
    message_type: Mapped[str] = mapped_column(String(20), default="text")
    content: Mapped[str] = mapped_column(Text, default="")
    attachment_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    delivery_status: Mapped[str] = mapped_column(
        String(20), default="pending", index=True
    )
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )

    conversation = relationship("Conversation", back_populates="messages")
