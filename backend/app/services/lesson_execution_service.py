from datetime import datetime, timezone
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.course import Course
from app.models.exercise import Exercise
from app.models.lesson import Lesson
from app.models.skill import Skill
from app.models.unit import Unit
from app.models.user import User
from app.models.user_stats import UserStats
from app.models.user_course_progress import UserCourseProgress
from app.models.user_skill_progress import UserSkillProgress
from app.models.user_lesson_progress import UserLessonProgress
from app.models.user_exercise_progress import UserExerciseProgress
from app.services.gamification_service import (
    record_lesson_completion,
    regenerate_hearts,
)


XP_CONFIG = {
    "correct_exercise": 0,
    "lesson_completion": 20,
}


class LessonExecutionError(Exception):
    pass


class LessonExecutionNotFoundError(LessonExecutionError):
    pass


class LessonExecutionConflictError(LessonExecutionError):
    pass


def normalize_text(value: Any) -> str:
    if isinstance(value, str):
        return " ".join(value.strip().casefold().split())
    return " ".join(str(value).strip().casefold().split())


def matching_pairs_from_answer(answer: Any) -> set[tuple[str, str]]:
    pairs: set[tuple[str, str]] = set()

    if isinstance(answer, dict):
        for left, right in answer.items():
            pairs.add((normalize_text(left), normalize_text(right)))
        return pairs

    if isinstance(answer, list):
        for item in answer:
            if isinstance(item, dict):
                left = item.get("left", item.get("telugu"))
                right = item.get("right", item.get("english"))
                if left is not None and right is not None:
                    pairs.add((normalize_text(left), normalize_text(right)))
            elif isinstance(item, str) and "=" in item:
                left, right = item.split("=", 1)
                pairs.add((normalize_text(left), normalize_text(right)))
        return pairs

    if isinstance(answer, str):
        for pair in answer.split("|"):
            if "=" not in pair:
                continue
            left, right = pair.split("=", 1)
            pairs.add((normalize_text(left), normalize_text(right)))

    return pairs


def validate_answer(exercise: Exercise, answer: Any) -> bool:
    exercise_type = exercise.exercise_type
    correct_answer = exercise.correct_answer

    if exercise_type == "matching_pairs":
        submitted = matching_pairs_from_answer(answer)
        stored = matching_pairs_from_answer(correct_answer)
        return bool(submitted) and submitted == stored

    if exercise_type == "word_bank":
        if isinstance(answer, list):
            submitted = " ".join(normalize_text(item) for item in answer)
        else:
            submitted = normalize_text(answer)
        return submitted == normalize_text(correct_answer)

    return normalize_text(answer) == normalize_text(correct_answer)


def ordered_exercises(db: Session, lesson_id: int) -> list[Exercise]:
    return (
        db.query(Exercise)
        .filter(Exercise.lesson_id == lesson_id)
        .order_by(Exercise.order, Exercise.id)
        .all()
    )


def correctly_completed_exercise_ids(
    db: Session,
    user_id: int,
    exercise_ids: list[int],
) -> set[int]:
    if not exercise_ids:
        return set()
    rows = (
        db.query(UserExerciseProgress.exercise_id)
        .filter(
            UserExerciseProgress.user_id == user_id,
            UserExerciseProgress.exercise_id.in_(exercise_ids),
        )
        .all()
    )
    return {row.exercise_id for row in rows}


def lesson_context(db: Session, lesson_id: int) -> tuple[Lesson, Skill, Unit, Course]:
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if lesson is None:
        raise LessonExecutionNotFoundError("Lesson not found")

    skill = db.query(Skill).filter(Skill.id == lesson.skill_id).first()
    if skill is None:
        raise LessonExecutionNotFoundError("Skill not found")

    unit = db.query(Unit).filter(Unit.id == skill.unit_id).first()
    if unit is None:
        raise LessonExecutionNotFoundError("Unit not found")

    course = db.query(Course).filter(Course.id == unit.course_id).first()
    if course is None:
        raise LessonExecutionNotFoundError("Course not found")

    return lesson, skill, unit, course


def validate_lesson_execution(
    db: Session,
    user_id: int,
    lesson_id: int,
) -> tuple[User, Lesson, Skill, Unit, Course, UserStats]:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise LessonExecutionNotFoundError("User not found")

    lesson, skill, unit, course = lesson_context(db, lesson_id)

    stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
    if stats is None:
        raise LessonExecutionConflictError("User stats not found")

    regenerate_hearts(db, stats)

    course_progress = (
        db.query(UserCourseProgress)
        .filter(
            UserCourseProgress.user_id == user_id,
            UserCourseProgress.course_id == course.id,
        )
        .first()
    )
    if course_progress is None:
        raise LessonExecutionConflictError("Course has not been started")

    skill_progress = (
        db.query(UserSkillProgress)
        .filter(
            UserSkillProgress.user_id == user_id,
            UserSkillProgress.skill_id == skill.id,
        )
        .first()
    )
    if skill_progress is None:
        raise LessonExecutionConflictError("Skill is locked")

    already_completed = (
        db.query(UserLessonProgress)
        .filter(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.lesson_id == lesson.id,
        )
        .first()
    )
    if already_completed is not None:
        raise LessonExecutionConflictError("Lesson has already been completed")

    earlier_lessons = (
        db.query(Lesson)
        .filter(
            Lesson.skill_id == skill.id,
            (Lesson.order < lesson.order)
            | ((Lesson.order == lesson.order) & (Lesson.id < lesson.id)),
        )
        .order_by(Lesson.order, Lesson.id)
        .all()
    )
    earlier_ids = [earlier.id for earlier in earlier_lessons]
    completed_lesson_ids = {
        row.lesson_id
        for row in db.query(UserLessonProgress.lesson_id)
        .filter(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.lesson_id.in_(earlier_ids),
        )
        .all()
    } if earlier_ids else set()
    if len(completed_lesson_ids) != len(earlier_ids):
        raise LessonExecutionConflictError("Lesson is locked")

    if stats.hearts <= 0:
        raise LessonExecutionConflictError("No hearts remaining")

    return user, lesson, skill, unit, course, stats


def next_lesson_after_completion(
    db: Session,
    lesson: Lesson,
    skill: Skill,
    course: Course,
) -> tuple[int | None, int | None]:
    current_lesson = (
        db.query(Lesson)
        .filter(Lesson.skill_id == skill.id)
        .order_by(Lesson.order, Lesson.id)
        .all()
    )
    lesson_ids = [item.id for item in current_lesson]

    try:
        current_index = lesson_ids.index(lesson.id)
    except ValueError:
        current_index = -1

    if current_index >= 0 and current_index + 1 < len(current_lesson):
        return current_lesson[current_index + 1].id, None

    ordered_skills = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .filter(Unit.course_id == course.id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .all()
    )
    skill_ids = [item.id for item in ordered_skills]
    try:
        skill_index = skill_ids.index(skill.id)
    except ValueError:
        return None, None

    if skill_index + 1 >= len(ordered_skills):
        return None, None

    next_skill = ordered_skills[skill_index + 1]
    next_lessons = (
        db.query(Lesson)
        .filter(Lesson.skill_id == next_skill.id)
        .order_by(Lesson.order, Lesson.id)
        .all()
    )
    next_lesson_id = next_lessons[0].id if next_lessons else None
    return next_lesson_id, next_skill.id


def submit_exercise_answer(
    db: Session,
    user_id: int,
    lesson_id: int,
    exercise_id: int,
    answer: Any,
) -> dict:
    _, lesson, skill, _, course, stats = validate_lesson_execution(
        db,
        user_id,
        lesson_id,
    )

    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).first()
    if exercise is None or exercise.lesson_id != lesson.id:
        raise LessonExecutionNotFoundError(
            "Exercise not found for this lesson"
        )

    is_correct = validate_answer(exercise, answer)

    if not is_correct:
        stats.hearts = max(0, stats.hearts - 1)
        if stats.hearts < 5:
            stats.hearts_updated_at = datetime.now(timezone.utc)
        db.commit()

        exercises = ordered_exercises(db, lesson.id)
        exercise_ids = [item.id for item in exercises]
        completed_ids = correctly_completed_exercise_ids(
            db,
            user_id,
            exercise_ids,
        )
        db.refresh(stats)
        return {
            "is_correct": False,
            "exercise_id": exercise.id,
            "feedback": "Incorrect. Please try again.",
            "explanation": exercise.explanation,
            "current_hearts": stats.hearts,
            "lesson_completed": False,
            "completed_exercises": len(completed_ids),
            "total_exercises": len(exercises),
            "awarded_xp": 0,
            "total_xp": stats.xp,
            "next_lesson_id": None,
            "next_unlocked_skill_id": None,
            "unlocked_achievements": [],
        }

    existing_exercise_progress = (
        db.query(UserExerciseProgress)
        .filter(
            UserExerciseProgress.user_id == user_id,
            UserExerciseProgress.exercise_id == exercise.id,
        )
        .first()
    )
    if existing_exercise_progress is None:
        db.add(UserExerciseProgress(
            user_id=user_id,
            exercise_id=exercise.id,
            answered_correctly_at=datetime.now(timezone.utc),
        ))

    db.flush()

    exercises = ordered_exercises(db, lesson.id)
    exercise_ids = [item.id for item in exercises]
    completed_ids = correctly_completed_exercise_ids(
        db,
        user_id,
        exercise_ids,
    )
    lesson_completed = (
        len(exercises) > 0
        and len(completed_ids) == len(exercises)
    )
    awarded_xp = 0
    next_lesson_id = None
    next_skill_id = None
    unlocked_achievement_names: list[str] = []

    if lesson_completed:
        lesson_progress = (
            db.query(UserLessonProgress)
            .filter(
                UserLessonProgress.user_id == user_id,
                UserLessonProgress.lesson_id == lesson.id,
            )
            .first()
        )
        if lesson_progress is None:
            db.add(UserLessonProgress(
                user_id=user_id,
                lesson_id=lesson.id,
                completed_at=datetime.now(timezone.utc),
            ))
            try:
                db.flush()
            except IntegrityError:
                db.rollback()
                lesson_completed = True
                awarded_xp = 0
                next_lesson_id = None
                next_skill_id = None
                stats = db.query(UserStats).filter(
                    UserStats.user_id == user_id
                ).first()
            else:
                stats.xp += XP_CONFIG["lesson_completion"]
                stats.total_completed_lessons += 1
                awarded_xp = XP_CONFIG["lesson_completion"]
                unlocked_achievements = record_lesson_completion(
                    db,
                    stats,
                    awarded_xp,
                )
                unlocked_achievement_names = [
                    achievement.name
                    for achievement in unlocked_achievements
                ]

                course_progress = (
                    db.query(UserCourseProgress)
                    .filter(
                        UserCourseProgress.user_id == user_id,
                        UserCourseProgress.course_id == course.id,
                    )
                    .first()
                )
                if course_progress is not None:
                    course_progress.updated_at = datetime.now(timezone.utc)

                skill_lessons = (
                    db.query(Lesson)
                    .filter(Lesson.skill_id == skill.id)
                    .all()
                )
                skill_lesson_ids = [item.id for item in skill_lessons]
                completed_skill_lesson_ids = {
                    row.lesson_id
                    for row in db.query(UserLessonProgress.lesson_id)
                    .filter(
                        UserLessonProgress.user_id == user_id,
                        UserLessonProgress.lesson_id.in_(skill_lesson_ids),
                    )
                    .all()
                } if skill_lesson_ids else set()
                skill_completed = (
                    len(skill_lesson_ids) > 0
                    and len(completed_skill_lesson_ids) == len(skill_lesson_ids)
                )

                if skill_completed:
                    ordered_skills = (
                        db.query(Skill)
                        .join(Unit, Skill.unit_id == Unit.id)
                        .filter(Unit.course_id == course.id)
                        .order_by(Unit.order, Skill.order, Skill.id)
                        .all()
                    )
                    skill_ids = [item.id for item in ordered_skills]
                    try:
                        current_index = skill_ids.index(skill.id)
                    except ValueError:
                        current_index = -1
                    if current_index + 1 < len(ordered_skills):
                        next_skill = ordered_skills[current_index + 1]
                        existing_skill_progress = (
                            db.query(UserSkillProgress)
                            .filter(
                                UserSkillProgress.user_id == user_id,
                                UserSkillProgress.skill_id == next_skill.id,
                            )
                            .first()
                        )
                        if existing_skill_progress is None:
                            db.add(UserSkillProgress(
                                user_id=user_id,
                                skill_id=next_skill.id,
                                unlocked_at=datetime.now(timezone.utc),
                            ))
                        next_skill_id = next_skill.id

                next_lesson_id, same_skill_next_skill_id = next_lesson_after_completion(
                    db,
                    lesson,
                    skill,
                    course,
                )
                if next_skill_id is None:
                    next_skill_id = same_skill_next_skill_id

    db.commit()
    db.refresh(stats)

    return {
        "is_correct": True,
 "exercise_id": exercise.id,
        "feedback": "Correct!",
        "explanation": exercise.explanation,
        "current_hearts": stats.hearts,
        "lesson_completed": lesson_completed,
        "completed_exercises": len(completed_ids),
        "total_exercises": len(exercises),
        "awarded_xp": awarded_xp,
        "total_xp": stats.xp,
        "next_lesson_id": next_lesson_id,
        "next_unlocked_skill_id": next_skill_id,
        "unlocked_achievements": unlocked_achievement_names,
    }
