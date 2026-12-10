from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.models.achievement import Achievement
from app.models.course import Course
from app.models.daily_activity import DailyActivity
from app.models.lesson import Lesson
from app.models.skill import Skill
from app.models.unit import Unit
from app.models.user import User
from app.models.user_achievement import UserAchievement
from app.models.user_lesson_progress import UserLessonProgress
from app.models.user_stats import UserStats
from app.services.gamification_service import (
    APP_TIMEZONE,
    HEART_RECOVERY_MINUTES,
    MAX_HEARTS,
    application_today,
    regenerate_hearts,
)


def validate_user_stats(db: Session, user_id: int) -> tuple[User, UserStats]:
    user = db.query(User).filter(User.id == user_id).first()
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
    if user is None or stats is None:
        raise LookupError("User not found")
    return user, stats


def get_daily_goal(db: Session, user_id: int) -> dict:
    _, stats = validate_user_stats(db, user_id)
    today = application_today()
    activity = (
        db.query(DailyActivity)
        .filter(
            DailyActivity.user_id == user_id,
            DailyActivity.activity_date == today,
        )
        .first()
    )
    today_xp = activity.xp_earned if activity is not None else 0
    target = stats.daily_goal
    percentage = round(min(100.0, (today_xp / target) * 100), 2) if target > 0 else 0.0
    return {
        "target_xp": target,
        "today_xp": today_xp,
        "completion_percentage": percentage,
        "goal_completed": today_xp >= target,
        "activity_date": today,
    }


def update_daily_goal(db: Session, user_id: int, target: int) -> dict:
    _, stats = validate_user_stats(db, user_id)
    stats.daily_goal = target
    db.commit()
    return get_daily_goal(db, user_id)


def get_heart_status(db: Session, user_id: int) -> dict:
    _, stats = validate_user_stats(db, user_id)
    regenerate_hearts(db, stats)
    db.commit()

    next_heart_at = None
    if stats.hearts < MAX_HEARTS:
        if stats.hearts_updated_at is None:
            next_heart_at = datetime.now(timezone.utc) + timedelta(
                minutes=HEART_RECOVERY_MINUTES
            )
        else:
            last_update = stats.hearts_updated_at
            if last_update.tzinfo is None:
                last_update = last_update.replace(tzinfo=timezone.utc)
            next_heart_at = last_update + timedelta(
                minutes=HEART_RECOVERY_MINUTES
            )

    return {
        "hearts": stats.hearts,
        "max_hearts": MAX_HEARTS,
        "recovery_interval_minutes": HEART_RECOVERY_MINUTES,
        "next_heart_at": next_heart_at,
    }


def regenerate_hearts_endpoint(db: Session, user_id: int) -> dict:
    _, stats = validate_user_stats(db, user_id)
    regenerate_hearts(db, stats)
    db.commit()
    return get_heart_status(db, user_id)


def get_leaderboard(db: Session, limit: int = 10) -> list[dict]:
    limit = max(1, min(limit, 100))
    rows = (
        db.query(User.id, User.username, UserStats.xp)
        .join(UserStats, UserStats.user_id == User.id)
        .order_by(UserStats.xp.desc(), User.username.asc(), User.id.asc())
        .limit(limit)
        .all()
    )

    leaderboard = []
    previous_xp = None
    rank = 0
    for position, row in enumerate(rows, start=1):
        if previous_xp != row.xp:
            rank = position
        leaderboard.append({
            "rank": rank,
            "user_id": row.id,
            "username": row.username,
            "xp": row.xp,
        })
        previous_xp = row.xp
    return leaderboard


def get_profile(db: Session, user_id: int) -> dict:
    user, stats = validate_user_stats(db, user_id)
    regenerate_hearts(db, stats)

    daily = get_daily_goal(db, user_id)

    course = db.query(Course).order_by(Course.id).first()
    completed_lessons = 0
    total_lessons = 0
    course_percentage = 0.0
    if course is not None:
        lesson_ids = (
            db.query(Lesson.id)
            .join(Skill, Lesson.skill_id == Skill.id)
            .join(Unit, Skill.unit_id == Unit.id)
            .filter(Unit.course_id == course.id)
            .all()
        )
        lesson_ids = [row.id for row in lesson_ids]
        total_lessons = len(lesson_ids)
        if lesson_ids:
            completed_lessons = (
                db.query(UserLessonProgress)
                .filter(
                    UserLessonProgress.user_id == user_id,
                    UserLessonProgress.lesson_id.in_(lesson_ids),
                )
                .count()
            )
            course_percentage = round(
                (completed_lessons / total_lessons) * 100,
                2,
            )

    achievements = db.query(Achievement).order_by(Achievement.id).all()
    result = []
    for achievement in achievements:
        earned = (
            db.query(UserAchievement)
            .filter(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == achievement.id,
            )
            .first()
        )
        result.append({
            "code": achievement.code,
            "name": achievement.name,
            "description": achievement.description,
            "unlocked": earned is not None,
            "earned_at": earned.earned_at if earned else None,
        })

    db.commit()
    return {
        "user_id": user.id,
        "username": user.username,
        "xp": stats.xp,
        "hearts": stats.hearts,
        "current_streak": stats.current_streak,
        "longest_streak": stats.longest_streak,
        "total_completed_lessons": stats.total_completed_lessons,
        "today_xp": daily["today_xp"],
        "daily_goal": stats.daily_goal,
        "daily_goal_percentage": daily["completion_percentage"],
        "course_completion_percentage": course_percentage,
        "completed_lessons": completed_lessons,
        "total_lessons": total_lessons,
        "achievements": result,
    }
