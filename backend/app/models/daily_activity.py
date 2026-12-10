from sqlalchemy import Column, Date, ForeignKey, Integer, UniqueConstraint, Index
from sqlalchemy.orm import relationship

from app.db.database import Base


class DailyActivity(Base):
    __tablename__ = "daily_activity"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    activity_date = Column(Date, nullable=False)
    xp_earned = Column(Integer, default=0, nullable=False)

    __table_args__ = (
        UniqueConstraint("user_id", "activity_date", name="uq_daily_activity_user_date"),
        Index("ix_daily_activity_user_id", "user_id"),
        Index("ix_daily_activity_activity_date", "activity_date"),
    )

    user = relationship("User")
