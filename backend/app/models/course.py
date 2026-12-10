
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.database import Base


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    source_language = Column(String(50), nullable=False)
    target_language = Column(String(50), nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    units = relationship(
        "Unit",
        back_populates="course",
        cascade="all, delete-orphan",
    )
    learner_progress = relationship(
        "UserCourseProgress",
        back_populates="course",
    )
