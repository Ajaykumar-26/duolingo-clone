from pydantic import BaseModel, Field


class SkillCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    order: int = Field(ge=1)
    unit_id: int = Field(ge=1)


class SkillUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    order: int | None = Field(default=None, ge=1)
    unit_id: int | None = Field(default=None, ge=1)


class SkillResponse(BaseModel):
    id: int
    title: str
    description: str | None
    order: int
    unit_id: int

    model_config = {"from_attributes": True}
