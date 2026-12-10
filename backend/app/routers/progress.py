from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.progress import (
    CourseLessonListResponse,
    CourseProgressResponse,
    SkillProgressResponse,
    UnitProgressResponse,
)
from app.services.progress_service import (
    ProgressNotFoundError,
    get_course_lessons,
    get_course_progress,
    get_skill_progress,
    get_unit_progress,
    start_course,
)


router = APIRouter(prefix="/users", tags=["Progress"])


def progress_not_found(exc: ProgressNotFoundError) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=str(exc),
    )


@router.post(
    "/{user_id}/courses/{course_id}/start",
    response_model=CourseProgressResponse,
)
def start_course_progress(
    user_id: int,
    course_id: int,
    db: Session = Depends(get_db),
):
    try:
        return start_course(db, user_id, course_id)
    except ProgressNotFoundError as exc:
        raise progress_not_found(exc) from exc


@router.get(
    "/{user_id}/courses/{course_id}/progress",
    response_model=CourseProgressResponse,
)
def course_progress(
    user_id: int,
    course_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_course_progress(db, user_id, course_id)
    except ProgressNotFoundError as exc:
        raise progress_not_found(exc) from exc


@router.get(
    "/{user_id}/units/{unit_id}/progress",
    response_model=UnitProgressResponse,
)
def unit_progress(
    user_id: int,
    unit_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_unit_progress(db, user_id, unit_id)
    except ProgressNotFoundError as exc:
        raise progress_not_found(exc) from exc


@router.get(
    "/{user_id}/skills/{skill_id}/progress",
    response_model=SkillProgressResponse,
)
def skill_progress(
    user_id: int,
    skill_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_skill_progress(db, user_id, skill_id)
    except ProgressNotFoundError as exc:
        raise progress_not_found(exc) from exc


@router.get(
    "/{user_id}/courses/{course_id}/lessons",
    response_model=CourseLessonListResponse,
)
def course_lessons(
    user_id: int,
    course_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_course_lessons(db, user_id, course_id)
    except ProgressNotFoundError as exc:
        raise progress_not_found(exc) from exc
