from pydantic import BaseModel, Field


class LessonCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    order: int = Field(ge=1)
    skill_id: int = Field(ge=1)


class LessonUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    order: int | None = Field(default=None, ge=1)
    skill_id: int | None = Field(default=None, ge=1)


class LessonResponse(BaseModel):
    id: int
    title: str
    order: int
    skill_id: int

    model_config = {"from_attributes": True}
