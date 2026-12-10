from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.lesson import Lesson
from app.models.skill import Skill
from app.models.unit import Unit
from app.models.user import User
from app.models.user_course_progress import UserCourseProgress
from app.models.user_lesson_progress import UserLessonProgress
from app.models.user_skill_progress import UserSkillProgress


class ProgressNotFoundError(Exception):
    pass


def percentage(completed: int, total: int) -> float:
    if total == 0:
        return 0.0
    return round((completed / total) * 100, 2)


def validate_user(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise ProgressNotFoundError("User not found")
    return user


def get_course(db: Session, course_id: int) -> Course:
    course = db.query(Course).filter(Course.id == course_id).first()
    if course is None:
        raise ProgressNotFoundError("Course not found")
    return course


def get_unit(db: Session, unit_id: int) -> Unit:
    unit = db.query(Unit).filter(Unit.id == unit_id).first()
    if unit is None:
        raise ProgressNotFoundError("Unit not found")
    return unit


def get_skill(db: Session, skill_id: int) -> Skill:
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if skill is None:
        raise ProgressNotFoundError("Skill not found")
    return skill


def ordered_skills_for_course(db: Session, course_id: int) -> list[Skill]:
    return (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .filter(Unit.course_id == course_id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .all()
    )


def ordered_lessons_for_skill(db: Session, skill_id: int) -> list[Lesson]:
    return (
        db.query(Lesson)
        .filter(Lesson.skill_id == skill_id)
        .order_by(Lesson.order, Lesson.id)
        .all()
    )


def ordered_lessons_for_course(db: Session, course_id: int) -> list[Lesson]:
    return (
        db.query(Lesson)
        .join(Skill, Lesson.skill_id == Skill.id)
        .join(Unit, Skill.unit_id == Unit.id)
        .filter(Unit.course_id == course_id)
        .order_by(Unit.order, Skill.order, Lesson.order, Lesson.id)
        .all()
    )


def completed_lesson_ids(db: Session, user_id: int, lesson_ids: list[int]) -> set[int]:
    if not lesson_ids:
        return set()
    rows = (
        db.query(UserLessonProgress.lesson_id)
        .filter(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.lesson_id.in_(lesson_ids),
        )
        .all()
    )
    return {row.lesson_id for row in rows}


def skill_completion(db: Session, user_id: int, skill_id: int) -> tuple[int, int, bool]:
    lessons = ordered_lessons_for_skill(db, skill_id)
    lesson_ids = [lesson.id for lesson in lessons]
    completed_ids = completed_lesson_ids(db, user_id, lesson_ids)
    completed = len(completed_ids)
    total = len(lesson_ids)
    is_completed = total > 0 and completed == total
    return completed, total, is_completed


def get_skill_status(
    db: Session,
    user_id: int,
    skill_id: int,
) -> tuple[str, datetime | None]:
    progress = (
        db.query(UserSkillProgress)
        .filter(
            UserSkillProgress.user_id == user_id,
            UserSkillProgress.skill_id == skill_id,
        )
        .first()
    )

    if progress is None:
        return "locked", None

    _, _, is_completed = skill_completion(db, user_id, skill_id)
    if is_completed:
        return "completed", progress.unlocked_at
    return "available", progress.unlocked_at


def get_course_progress(db: Session, user_id: int, course_id: int) -> dict:
    validate_user(db, user_id)
    get_course(db, course_id)

    course_progress = (
        db.query(UserCourseProgress)
        .filter(
            UserCourseProgress.user_id == user_id,
            UserCourseProgress.course_id == course_id,
        )
        .first()
    )
    lessons = ordered_lessons_for_course(db, course_id)
    lesson_ids = [lesson.id for lesson in lessons]
    completed_ids = completed_lesson_ids(db, user_id, lesson_ids)
    completed = len(completed_ids)
    total = len(lesson_ids)
    status = "completed" if course_progress is not None and total > 0 and completed == total else (
        "in_progress" if course_progress is not None else "not_started"
    )

    return {
        "course_id": course_id,
        "started": course_progress is not None,
        "started_at": course_progress.started_at if course_progress is not None else None,
        "completed_lessons": completed,
        "total_lessons": total,
        "completion_percentage": percentage(completed, total),
        "status": status,
    }


def get_unit_progress(db: Session, user_id: int, unit_id: int) -> dict:
    validate_user(db, user_id)
    unit = get_unit(db, unit_id)

    skills = (
        db.query(Skill)
        .filter(Skill.unit_id == unit_id)
        .order_by(Skill.order, Skill.id)
        .all()
    )
    skill_items = []
    completed_skills = 0
    unit_completed_lessons = 0
    unit_total_lessons = 0

    for skill in skills:
        completed, total, is_completed = skill_completion(db, user_id, skill.id)
        status, unlocked_at = get_skill_status(db, user_id, skill.id)
        if is_completed:
            completed_skills += 1
        unit_completed_lessons += completed
        unit_total_lessons += total
        skill_items.append({
            "skill_id": skill.id,
            "title": skill.title,
            "status": status,
            "completed_lessons": completed,
            "total_lessons": total,
            "completion_percentage": percentage(completed, total),
            "unlocked_at": unlocked_at,
        })

    total_skills = len(skills)
    unit_completion_percentage = (
        percentage(completed_skills, total_skills)
        if total_skills > 0
        else 0.0
    )
    return {
        "unit_id": unit.id,
        "completed_skills": completed_skills,
        "total_skills": total_skills,
        "completion_percentage": unit_completion_percentage,
        "completed_lessons": unit_completed_lessons,
        "total_lessons": unit_total_lessons,
        "skills": skill_items,
    }


def get_skill_progress(db: Session, user_id: int, skill_id: int) -> dict:
    validate_user(db, user_id)
    get_skill(db, skill_id)
    completed, total, _ = skill_completion(db, user_id, skill_id)
    status, unlocked_at = get_skill_status(db, user_id, skill_id)
    return {
        "skill_id": skill_id,
        "status": status,
        "completed_lessons": completed,
        "total_lessons": total,
        "completion_percentage": percentage(completed, total),
        "unlocked_at": unlocked_at,
    }


def get_course_lessons(db: Session, user_id: int, course_id: int) -> dict:
    validate_user(db, user_id)
    get_course(db, course_id)

    lessons = ordered_lessons_for_course(db, course_id)
    lesson_items = []

    for lesson in lessons:
        progress = (
            db.query(UserLessonProgress)
            .filter(
                UserLessonProgress.user_id == user_id,
                UserLessonProgress.lesson_id == lesson.id,
            )
            .first()
        )
        if progress is not None:
            status = "completed"
            completed_at = progress.completed_at
        else:
            skill_status, _ = get_skill_status(db, user_id, lesson.skill_id)
            earlier_lessons = (
                db.query(Lesson)
                .filter(
                    Lesson.skill_id == lesson.skill_id,
                    (Lesson.order < lesson.order)
                    | ((Lesson.order == lesson.order) & (Lesson.id < lesson.id)),
                )
                .all()
            )
            earlier_ids = [earlier.id for earlier in earlier_lessons]
            earlier_completed = completed_lesson_ids(db, user_id, earlier_ids)
            prerequisites_complete = (
                len(earlier_ids) == len(earlier_completed)
            )
            if skill_status != "locked" and prerequisites_complete:
                status = "available"
            else:
                status = "locked"
            completed_at = None

        lesson_items.append({
            "lesson_id": lesson.id,
            "title": lesson.title,
            "status": status,
            "completed_at": completed_at,
        })

    return {
        "course_id": course_id,
        "lessons": lesson_items,
    }


def start_course(db: Session, user_id: int, course_id: int) -> dict:
    validate_user(db, user_id)
    get_course(db, course_id)

    course_progress = (
        db.query(UserCourseProgress)
        .filter(
            UserCourseProgress.user_id == user_id,
            UserCourseProgress.course_id == course_id,
        )
        .first()
    )

    first_skill = ordered_skills_for_course(db, course_id)
    first_skill = first_skill[0] if first_skill else None

    try:
        if course_progress is None:
            course_progress = UserCourseProgress(
                user_id=user_id,
                course_id=course_id,
                started_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            db.add(course_progress)
            db.flush()

        if first_skill is not None:
            skill_progress = (
                db.query(UserSkillProgress)
                .filter(
                    UserSkillProgress.user_id == user_id,
                    UserSkillProgress.skill_id == first_skill.id,
                )
                .first()
            )
            if skill_progress is None:
                db.add(UserSkillProgress(
                    user_id=user_id,
                    skill_id=first_skill.id,
                    unlocked_at=datetime.now(timezone.utc),
                ))
                db.flush()

        db.commit()
    except IntegrityError:
        db.rollback()

        course_progress = (
            db.query(UserCourseProgress)
            .filter(
                UserCourseProgress.user_id == user_id,
                UserCourseProgress.course_id == course_id,
            )
            .first()
        )
        if course_progress is None:
            raise

        if first_skill is not None:
            skill_progress = (
                db.query(UserSkillProgress)
                .filter(
                    UserSkillProgress.user_id == user_id,
                    UserSkillProgress.skill_id == first_skill.id,
                )
                .first()
            )
            if skill_progress is None:
                try:
                    db.add(UserSkillProgress(
                        user_id=user_id,
                        skill_id=first_skill.id,
                        unlocked_at=datetime.now(timezone.utc),
                    ))
                    db.commit()
                except IntegrityError:
                    db.rollback()

    return get_course_progress(db, user_id, course_id)
