from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.gamification import (
    DailyGoalResponse,
    DailyGoalUpdate,
    HeartStatusResponse,
    LeaderboardEntry,
    ProfileResponse,
)
from app.services.gamification_api_service import (
    get_daily_goal,
    get_heart_status,
    get_leaderboard,
    get_profile,
    regenerate_hearts_endpoint,
    update_daily_goal,
)


router = APIRouter(tags=["Gamification"])


def not_found(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


@router.get("/users/{user_id}/daily-goal", response_model=DailyGoalResponse)
def daily_goal(user_id: int, db: Session = Depends(get_db)):
    try:
        return get_daily_goal(db, user_id)
    except LookupError as exc:
        raise not_found(str(exc)) from exc


@router.put("/users/{user_id}/daily-goal", response_model=DailyGoalResponse)
def set_daily_goal(
    user_id: int,
    goal: DailyGoalUpdate,
    db: Session = Depends(get_db),
):
    try:
        return update_daily_goal(db, user_id, goal.daily_goal)
    except LookupError as exc:
        raise not_found(str(exc)) from exc


@router.get("/users/{user_id}/hearts", response_model=HeartStatusResponse)
def heart_status(user_id: int, db: Session = Depends(get_db)):
    try:
        return get_heart_status(db, user_id)
    except LookupError as exc:
        raise not_found(str(exc)) from exc


@router.post("/users/{user_id}/hearts/regenerate", response_model=HeartStatusResponse)
def regenerate_hearts(user_id: int, db: Session = Depends(get_db)):
    try:
        return regenerate_hearts_endpoint(db, user_id)
    except LookupError as exc:
        raise not_found(str(exc)) from exc


@router.get("/leaderboard", response_model=list[LeaderboardEntry])
def leaderboard(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return get_leaderboard(db, limit)


@router.get("/users/{user_id}/profile", response_model=ProfileResponse)
def profile(user_id: int, db: Session = Depends(get_db)):
    try:
        return get_profile(db, user_id)
    except LookupError as exc:
        raise not_found(str(exc)) from exc
