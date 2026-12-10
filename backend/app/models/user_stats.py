from sqlalchemy import Column, Integer, ForeignKey, Date, DateTime
from sqlalchemy.orm import relationship

from app.db.database import Base


class UserStats(Base):
    __tablename__ = "user_stats"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    xp = Column(Integer, default=0, nullable=False)
    hearts = Column(Integer, default=5, nullable=False)
    current_streak = Column(Integer, default=0, nullable=False)
    total_completed_lessons = Column(Integer, default=0, nullable=False)
    gems = Column(Integer, default=0, nullable=False)
    longest_streak = Column(Integer, default=0, nullable=False)
    last_activity_date = Column(Date, nullable=True)
    hearts_updated_at = Column(DateTime(timezone=True), nullable=True)
    daily_goal = Column(Integer, default=50, nullable=False)

    user = relationship("User", back_populates="stats")