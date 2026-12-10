from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class UserSkillProgress(Base):
    __tablename__ = "user_skill_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    skill_id = Column(
        Integer,
        ForeignKey("skills.id", ondelete="RESTRICT"),
        nullable=False,
    )
    unlocked_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_user_skill_progress"),
        Index("ix_user_skill_progress_user_id", "user_id"),
        Index("ix_user_skill_progress_skill_id", "skill_id"),
    )

    user = relationship("User", back_populates="skill_progress")
    skill = relationship("Skill", back_populates="learner_progress")
