
from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = {
        "from_attributes": True
    }


class UserStatsResponse(BaseModel):
    xp: int
    hearts: int
    current_streak: int
    total_completed_lessons: int
    gems: int
    longest_streak: int = 0
    last_activity_date: date | None = None
    daily_goal: int = 50
    hearts_updated_at: datetime | None = None

    model_config = {
        "from_attributes": True
    }
