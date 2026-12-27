from sqlalchemy import Column, Integer,String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

from sqlalchemy import UniqueConstraint

class GroupMember(Base):
    __tablename__ = "group_members"

    __table_args__ = (
        UniqueConstraint(
            "group_id",
            "user_id",
            name="uq_group_members_group_user"
        ),
    )
    id = Column(Integer, primary_key=True, index=True)
    group = relationship("Group", back_populates="members")
    group_id = Column(Integer, ForeignKey("groups.id",ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id",ondelete="CASCADE"), nullable=False)
    role = Column(String, default="member", nullable=False)  # "member" or "admin"
