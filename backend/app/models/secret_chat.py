from datetime import datetime, timezone
import secrets

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


def generate_chat_key():
    return secrets.token_hex(32)


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class SecretChat(Base):
    __tablename__ = "secret_chats"

    __table_args__ = (
        UniqueConstraint(
            "user1_id",
            "user2_id",
            name="uq_secret_chat_users"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user1_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    user2_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    encryption_key = Column(
        String(64),
        nullable=False,
        default=generate_chat_key
    )

    created_at = Column(
        DateTime,
        default=utc_now,
        nullable=False
    )

    messages = relationship(
        "Message",
        back_populates="secret_chat",
        cascade="all, delete-orphan"
    )
