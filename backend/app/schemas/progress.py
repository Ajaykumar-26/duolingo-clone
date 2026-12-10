from datetime import datetime

from pydantic import BaseModel


class SkillProgressItem(BaseModel):
    skill_id: int
    title: str
    status: str
    completed_lessons: int
    total_lessons: int
    completion_percentage: float
    unlocked_at: datetime | None

    model_config = {"from_attributes": True}


class CourseProgressResponse(BaseModel):
    course_id: int
    started: bool
    started_at: datetime | None
    completed_lessons: int
    total_lessons: int
    completion_percentage: float
    status: str

    model_config = {"from_attributes": True}


class UnitProgressResponse(BaseModel):
    unit_id: int
    completed_skills: int
    total_skills: int
    completion_percentage: float
    completed_lessons: int
    total_lessons: int
    skills: list[SkillProgressItem]

    model_config = {"from_attributes": True}


class SkillProgressResponse(BaseModel):
    skill_id: int
    status: str
    completed_lessons: int
    total_lessons: int
    completion_percentage: float
    unlocked_at: datetime | None

    model_config = {"from_attributes": True}


class CourseLessonItem(BaseModel):
    lesson_id: int
    title: str
    status: str
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class CourseLessonListResponse(BaseModel):
    course_id: int
    lessons: list[CourseLessonItem]

    model_config = {"from_attributes": True}
