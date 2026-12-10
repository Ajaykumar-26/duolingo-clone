
from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.db.database import Base


class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)

    question = Column(Text, nullable=False)
    exercise_type = Column(String(50), nullable=False)

    options = Column(JSON, nullable=True)
    correct_answer = Column(String(255), nullable=False)
    explanation = Column(Text, nullable=True)

    order = Column(Integer, nullable=False)

    lesson_id = Column(
        Integer,
        ForeignKey("lessons.id"),
        nullable=False,
    )

    lesson = relationship("Lesson", back_populates="exercises")
    learner_progress = relationship(
        "UserExerciseProgress",
        back_populates="exercise",
    )
