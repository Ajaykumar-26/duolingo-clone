from pydantic import BaseModel, Field


class CourseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    source_language: str = Field(min_length=1, max_length=50)
    target_language: str = Field(min_length=1, max_length=50)
    is_active: bool = True


class CourseUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    source_language: str = Field(min_length=1, max_length=50)
    target_language: str = Field(min_length=1, max_length=50)
    is_active: bool = True


class CourseResponse(BaseModel):
    id: int
    title: str
    description: str | None
    source_language: str
    target_language: str
    is_active: bool

    model_config = {"from_attributes": True}
