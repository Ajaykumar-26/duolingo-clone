from pydantic import BaseModel, Field


class UnitCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    order: int = Field(ge=1)
    course_id: int = Field(ge=1)


class UnitUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    order: int | None = Field(default=None, ge=1)
    course_id: int | None = Field(default=None, ge=1)


class UnitResponse(BaseModel):
    id: int
    title: str
    description: str | None
    order: int
    course_id: int

    model_config = {"from_attributes": True}
