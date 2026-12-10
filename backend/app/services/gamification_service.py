import os
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.models.achievement import Achievement
from app.models.daily_activity import DailyActivity
from app.models.lesson import Lesson
from app.models.user import User
from app.models.user_achievement import UserAchievement
from app.models.user_lesson_progress import UserLessonProgress
from app.models.user_stats import UserStats


APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Kolkata")
HEART_RECOVERY_MINUTES = int(os.getenv("HEART_RECOVERY_MINUTES", "30"))
MAX_HEARTS = 5

ACHIEVEMENT_DEFINITIONS = [
    ("first_lesson", "First Lesson", "Complete your first lesson."),
    ("getting_started", "Getting Started", "Complete five lessons."),
    ("dedicated_learner", "Dedicated Learner", "Complete ten lessons."),
    ("xp_collector", "XP Collector", "Earn 100 XP."),
    ("streak_starter", "Streak Starter", "Maintain a three-day streak."),
    ("week_warrior", "Week Warrior", "Maintain a seven-day streak."),
]


def application_today() -> date:
    return datetime.now(ZoneInfo(APP_TIMEZONE)).date()


def seed_achievements(db: Session) -> None:
    for code, name, description in ACHIEVEMENT_DEFINITIONS:
        achievement = (
            db.query(Achievement)
            .filter(Achievement.code == code)
            .first()
        )
        if achievement is None:
            db.add(Achievement(code=code, name=name, description=description))
    db.flush()


def regenerate_hearts(db: Session, stats: UserStats) -> int:
    now = datetime.now(timezone.utc)
    if stats.hearts >= MAX_HEARTS:
        stats.hearts = MAX_HEARTS
        stats.hearts_updated_at = None
        db.flush()
        return stats.hearts

    if stats.hearts_updated_at is None:
        stats.hearts_updated_at = now
        db.flush()
        return stats.hearts

    last_update = stats.hearts_updated_at
    if last_update.tzinfo is None:
        last_update = last_update.replace(tzinfo=timezone.utc)

    elapsed = now - last_update
    interval = timedelta(minutes=HEART_RECOVERY_MINUTES)
    if elapsed < interval:
        db.flush()
        return stats.hearts

    hearts_to_add = int(elapsed // interval)
    stats.hearts = min(MAX_HEARTS, stats.hearts + hearts_to_add)

    if stats.hearts >= MAX_HEARTS:
        stats.hearts_updated_at = None
    else:
        stats.hearts_updated_at = last_update + (
            interval * hearts_to_add
        )
    db.flush()
    return stats.hearts


def award_achievement(db: Session, stats: UserStats, code: str) -> Achievement | None:
    achievement = (
        db.query(Achievement)
        .filter(Achievement.code == code)
        .first()
    )
    if achievement is None:
        return None

    existing = (
        db.query(UserAchievement)
        .filter(
            UserAchievement.user_id == stats.user_id,
            UserAchievement.achievement_id == achievement.id,
        )
        .first()
    )
    if existing is not None:
        return None

    db.add(UserAchievement(
        user_id=stats.user_id,
        achievement_id=achievement.id,
    ))
    db.flush()
    return achievement


def evaluate_achievements(db: Session, stats: UserStats) -> list[Achievement]:
    seed_achievements(db)
    newly_awarded: list[Achievement] = []

    completed = stats.total_completed_lessons
    if completed >= 1:
        achievement = award_achievement(db, stats, "first_lesson")
        if achievement:
            newly_awarded.append(achievement)
    if completed >= 5:
        achievement = award_achievement(db, stats, "getting_started")
        if achievement:
            newly_awarded.append(achievement)
    if completed >= 10:
        achievement = award_achievement(db, stats, "dedicated_learner")
        if achievement:
            newly_awarded.append(achievement)
    if stats.xp >= 100:
        achievement = award_achievement(db, stats, "xp_collector")
        if achievement:
            newly_awarded.append(achievement)
    if stats.current_streak >= 3:
        achievement = award_achievement(db, stats, "streak_starter")
        if achievement:
            newly_awarded.append(achievement)
    if stats.current_streak >= 7:
        achievement = award_achievement(db, stats, "week_warrior")
        if achievement:
            newly_awarded.append(achievement)

    return newly_awarded


def record_lesson_completion(
    db: Session,
    stats: UserStats,
    awarded_xp: int,
) -> list[Achievement]:
    today = application_today()

    if stats.last_activity_date == today:
        stats.current_streak = stats.current_streak or 1
    elif (
        stats.last_activity_date is not None
        and stats.last_activity_date == today - timedelta(days=1)
    ):
        stats.current_streak += 1
    else:
        stats.current_streak = 1

    stats.longest_streak = max(stats.longest_streak, stats.current_streak)
    stats.last_activity_date = today

    activity = (
        db.query(DailyActivity)
        .filter(
            DailyActivity.user_id == stats.user_id,
            DailyActivity.activity_date == today,
        )
        .first()
    )
    if activity is None:
        activity = DailyActivity(
            user_id=stats.user_id,
            activity_date=today,
            xp_earned=0,
        )
        db.add(activity)
    activity.xp_earned += awarded_xp
    db.flush()

    return evaluate_achievements(db, stats)


def get_daily_activity(db: Session, user_id: int) -> DailyActivity | None:
    today = application_today()
    return (
        db.query(DailyActivity)
        .filter(
            DailyActivity.user_id == user_id,
            DailyActivity.activity_date == today,
        )
        .first()
    )
