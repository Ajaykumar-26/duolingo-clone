
from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    order = Column(Integer, nullable=False)

    unit_id = Column(
        Integer,
        ForeignKey("units.id"),
        nullable=False,
    )

    unit = relationship("Unit", back_populates="skills")

    lessons = relationship(
        "Lesson",
        back_populates="skill",
        cascade="all, delete-orphan",
    )
    learner_progress = relationship(
        "UserSkillProgress",
        back_populates="skill",
    )
