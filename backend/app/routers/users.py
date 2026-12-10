from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.user import UserCreate, UserResponse, UserStatsResponse
from app.services.user_service import register_user
from app.models.user_stats import UserStats
from app.services.gamification_service import regenerate_hearts


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    try:
        return register_user(db, user_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.get(
    "/{user_id}/stats",
    response_model=UserStatsResponse,
)
def get_user_stats(
    user_id: int,
    db: Session = Depends(get_db),
):
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
    if stats is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User stats not found",
        )
    regenerate_hearts(db, stats)
    db.commit()
    return stats