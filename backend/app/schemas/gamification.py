from datetime import date, datetime

from pydantic import BaseModel, Field


class DailyGoalResponse(BaseModel):
    target_xp: int
    today_xp: int
    completion_percentage: float
    goal_completed: bool
    activity_date: date


class DailyGoalUpdate(BaseModel):
    daily_goal: int = Field(ge=1, le=1000)


class HeartStatusResponse(BaseModel):
    hearts: int
    max_hearts: int
    recovery_interval_minutes: int
    next_heart_at: datetime | None


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: int
    username: str
    xp: int


class AchievementResponse(BaseModel):
    code: str
    name: str
    description: str
    unlocked: bool
    earned_at: datetime | None


class ProfileResponse(BaseModel):
    user_id: int
    username: str
    xp: int
    hearts: int
    current_streak: int
    longest_streak: int
    total_completed_lessons: int
    today_xp: int
    daily_goal: int
    daily_goal_percentage: float
    course_completion_percentage: float
    completed_lessons: int
    total_lessons: int
    achievements: list[AchievementResponse]
