from typing import Any

from pydantic import BaseModel, Field


class ExerciseSubmissionRequest(BaseModel):
    exercise_id: int = Field(ge=1)
    answer: str | list[Any] | dict[str, Any]


class ExerciseSubmissionResponse(BaseModel):
    is_correct: bool
    exercise_id: int
    feedback: str
    explanation: str | None
    current_hearts: int
    lesson_completed: bool
    completed_exercises: int
    total_exercises: int
    awarded_xp: int
    total_xp: int
    next_lesson_id: int | None
    next_unlocked_skill_id: int | None
    unlocked_achievements: list[str] = []
