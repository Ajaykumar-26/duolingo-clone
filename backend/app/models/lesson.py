
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(100), nullable=False)
    order = Column(Integer, nullable=False)

    skill_id = Column(
        Integer,
        ForeignKey("skills.id"),
        nullable=False,
    )

    skill = relationship("Skill", back_populates="lessons")

    exercises = relationship(
        "Exercise",
        back_populates="lesson",
        cascade="all, delete-orphan",
    )
    learner_progress = relationship(
        "UserLessonProgress",
        back_populates="lesson",
    )
