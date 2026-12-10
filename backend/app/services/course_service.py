from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.course import Course
from app.models.unit import Unit
from app.models.skill import Skill
from app.models.lesson import Lesson
from app.models.exercise import Exercise
from app.schemas.course import CourseCreate, CourseUpdate
from app.models.user_course_progress import UserCourseProgress
from app.models.user_skill_progress import UserSkillProgress
from app.models.user_lesson_progress import UserLessonProgress


class ResourceNotFoundError(Exception):
    pass


class ResourceConflictError(Exception):
    pass


class ResourceInUseError(Exception):
    pass


def get_courses(db: Session) -> list[Course]:
    return db.query(Course).order_by(Course.id).all()


def get_course(db: Session, course_id: int) -> Course:
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise ResourceNotFoundError("Course not found")
    return course


def create_course(db: Session, course_data: CourseCreate) -> Course:
    existing = db.query(Course).filter(
        Course.title == course_data.title,
        Course.source_language == course_data.source_language,
        Course.target_language == course_data.target_language,
    ).first()
    if existing:
        raise ResourceConflictError("A matching course already exists")

    course = Course(**course_data.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return course


def update_course(
    db: Session,
    course_id: int,
    course_data: CourseUpdate,
) -> Course:
    course = get_course(db, course_id)
    updates = course_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(course, field, value)

    db.commit()
    db.refresh(course)
    return course


def delete_course(db: Session, course_id: int) -> None:
    course = get_course(db, course_id)
    course_progress = (
        db.query(UserCourseProgress)
        .filter(UserCourseProgress.course_id == course_id)
        .first()
    )
    if course_progress is not None:
        raise ResourceInUseError("Course cannot be deleted because learner progress references it")

    skill_progress = (
        db.query(UserSkillProgress)
        .join(Skill, UserSkillProgress.skill_id == Skill.id)
        .join(Unit, Skill.unit_id == Unit.id)
        .filter(Unit.course_id == course_id)
        .first()
    )
    if skill_progress is not None:
        raise ResourceInUseError("Course cannot be deleted because learner progress references it")

    lesson_progress = (
        db.query(UserLessonProgress)
        .join(Lesson, UserLessonProgress.lesson_id == Lesson.id)
        .join(Skill, Lesson.skill_id == Skill.id)
        .join(Unit, Skill.unit_id == Unit.id)
        .filter(Unit.course_id == course_id)
        .first()
    )
    if lesson_progress is not None:
        raise ResourceInUseError("Course cannot be deleted because learner progress references it")

    try:
        db.delete(course)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ResourceInUseError(
            "Course cannot be deleted because learner progress references it"
        ) from exc


def get_units(db: Session, course_id: int) -> list[Unit]:
    get_course(db, course_id)
    return (
        db.query(Unit)
        .filter(Unit.course_id == course_id)
        .order_by(Unit.order, Unit.id)
        .all()
    )


def get_unit(db: Session, unit_id: int) -> Unit:
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if unit is None:
        raise ResourceNotFoundError("Unit not found")
    return unit


def get_skills(db: Session, unit_id: int) -> list[Skill]:
    get_unit(db, unit_id)
    return (
        db.query(Skill)
        .filter(Skill.unit_id == unit_id)
        .order_by(Skill.order, Skill.id)
        .all()
    )


def get_skill(db: Session, skill_id: int) -> Skill:
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if skill is None:
        raise ResourceNotFoundError("Skill not found")
    return skill


def get_lessons(db: Session, skill_id: int) -> list[Lesson]:
    get_skill(db, skill_id)
    return (
        db.query(Lesson)
        .filter(Lesson.skill_id == skill_id)
        .order_by(Lesson.order, Lesson.id)
        .all()
    )


def get_lesson(db: Session, lesson_id: int) -> Lesson:
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if lesson is None:
        raise ResourceNotFoundError("Lesson not found")
    return lesson


def get_exercises(db: Session, lesson_id: int) -> list[Exercise]:
    get_lesson(db, lesson_id)
    return (
        db.query(Exercise)
        .filter(Exercise.lesson_id == lesson_id)
        .order_by(Exercise.order, Exercise.id)
        .all()
    )
