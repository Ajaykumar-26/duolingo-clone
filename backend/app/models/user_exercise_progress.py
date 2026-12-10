from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class UserExerciseProgress(Base):
    __tablename__ = "user_exercise_progress"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    exercise_id = Column(
        Integer,
        ForeignKey("exercises.id", ondelete="RESTRICT"),
        nullable=False,
    )
    answered_correctly_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "exercise_id",
            name="uq_user_exercise_progress",
        ),
        Index("ix_user_exercise_progress_user_id", "user_id"),
        Index("ix_user_exercise_progress_exercise_id", "exercise_id"),
    )

    user = relationship("User", back_populates="exercise_progress")
    exercise = relationship("Exercise", back_populates="learner_progress")
