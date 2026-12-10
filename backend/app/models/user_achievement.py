from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    achievement_id = Column(
        Integer,
        ForeignKey("achievements.id", ondelete="RESTRICT"),
        nullable=False,
    )
    earned_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),
        Index("ix_user_achievement_user_id", "user_id"),
        Index("ix_user_achievement_achievement_id", "achievement_id"),
    )

    user = relationship("User")
    achievement = relationship("Achievement")
