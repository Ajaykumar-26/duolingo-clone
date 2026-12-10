from typing import Any

from pydantic import BaseModel, Field


class ExerciseCreate(BaseModel):
    question: str = Field(min_length=1)
    exercise_type: str = Field(min_length=1, max_length=50)
    options: list[Any] | dict[str, Any] | None = None
    correct_answer: str = Field(min_length=1, max_length=255)
    explanation: str | None = None
    order: int = Field(ge=1)
    lesson_id: int = Field(ge=1)


class ExerciseUpdate(BaseModel):
    question: str | None = Field(default=None, min_length=1)
    exercise_type: str | None = Field(default=None, min_length=1, max_length=50)
    options: list[Any] | dict[str, Any] | None = None
    correct_answer: str | None = Field(default=None, min_length=1, max_length=255)
    explanation: str | None = None
    order: int | None = Field(default=None, ge=1)
    lesson_id: int | None = Field(default=None, ge=1)


class ExerciseResponse(BaseModel):
    id: int
    question: str
    exercise_type: str
    options: list[Any] | dict[str, Any] | None
    explanation: str | None
    order: int
    lesson_id: int

    model_config = {"from_attributes": True}
