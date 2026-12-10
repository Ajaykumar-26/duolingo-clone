from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse
from app.schemas.unit import UnitResponse
from app.schemas.skill import SkillResponse
from app.schemas.lesson import LessonResponse
from app.schemas.exercise import ExerciseResponse
from app.services.course_service import (
    ResourceConflictError,
    ResourceNotFoundError,
    create_course,
    delete_course,
    get_course,
    get_courses,
    get_exercises,
    get_lesson,
    get_lessons,
    get_skill,
    get_skills,
    get_unit,
    get_units,
    update_course,
    ResourceInUseError,
)


router = APIRouter(tags=["Courses"])


def not_found_error(exc: ResourceNotFoundError) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("/courses", response_model=list[CourseResponse])
def list_courses(db: Session = Depends(get_db)):
    return get_courses(db)


@router.get("/courses/{course_id}", response_model=CourseResponse)
def retrieve_course(course_id: int, db: Session = Depends(get_db)):
    try:
        return get_course(db, course_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.post(
    "/courses",
    response_model=CourseResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_course(course_data: CourseCreate, db: Session = Depends(get_db)):
    try:
        return create_course(db, course_data)
    except ResourceConflictError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.put("/courses/{course_id}", response_model=CourseResponse)
def replace_course(
    course_id: int,
    course_data: CourseUpdate,
    db: Session = Depends(get_db),
):
    try:
        return update_course(db, course_id, course_data)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_course(course_id: int, db: Session = Depends(get_db)):
    try:
        delete_course(db, course_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc
    except ResourceInUseError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.get(
    "/courses/{course_id}/units",
    response_model=list[UnitResponse],
)
def list_units(course_id: int, db: Session = Depends(get_db)):
    try:
        return get_units(db, course_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.get("/units/{unit_id}", response_model=UnitResponse)
def retrieve_unit(unit_id: int, db: Session = Depends(get_db)):
    try:
        return get_unit(db, unit_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.get(
    "/units/{unit_id}/skills",
    response_model=list[SkillResponse],
)
def list_skills(unit_id: int, db: Session = Depends(get_db)):
    try:
        return get_skills(db, unit_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.get("/skills/{skill_id}", response_model=SkillResponse)
def retrieve_skill(skill_id: int, db: Session = Depends(get_db)):
    try:
        return get_skill(db, skill_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.get(
    "/skills/{skill_id}/lessons",
    response_model=list[LessonResponse],
)
def list_lessons(skill_id: int, db: Session = Depends(get_db)):
    try:
        return get_lessons(db, skill_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.get("/lessons/{lesson_id}", response_model=LessonResponse)
def retrieve_lesson(lesson_id: int, db: Session = Depends(get_db)):
    try:
        return get_lesson(db, lesson_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc


@router.get(
    "/lessons/{lesson_id}/exercises",
    response_model=list[ExerciseResponse],
)
def list_exercises(lesson_id: int, db: Session = Depends(get_db)):
    try:
        return get_exercises(db, lesson_id)
    except ResourceNotFoundError as exc:
        raise not_found_error(exc) from exc
