from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Text,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime, timezone


def utcnow():
    return datetime.now(timezone.utc)

class Broadcast(Base):
    __tablename__ = "broadcasts"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    sender = relationship("User", back_populates="broadcasts")
    recipients = relationship(
        "BroadcastRecipient",
        back_populates="broadcast",
        cascade="all, delete-orphan",
    )

class BroadcastRecipient(Base):
    __tablename__ = "broadcast_recipients"
    __table_args__ = (
        UniqueConstraint(
            "broadcast_id",
            "recipient_id",
            name="uq_broadcast_recipients_broadcast_recipient",
        ),
        CheckConstraint(
            "status IN ('delivered', 'read', 'replied')",
            name="ck_broadcast_recipients_status",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    broadcast_id = Column(Integer, ForeignKey("broadcasts.id", ondelete="CASCADE"), nullable=False)
    recipient_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), default="delivered", nullable=False)

    broadcast = relationship("Broadcast", back_populates="recipients")
    recipient = relationship("User", back_populates="received_broadcasts")

