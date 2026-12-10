from datetime import date, timedelta
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models.achievement import Achievement
from app.models.daily_activity import DailyActivity
from app.models.user import User
from app.models.user_achievement import UserAchievement
from app.models.user_stats import UserStats
from app.services.gamification_service import (
    application_today,
    evaluate_achievements,
    record_lesson_completion,
    regenerate_hearts,
    seed_achievements,
)
from app.services.gamification_api_service import (
    get_leaderboard,
    get_profile,
)


@pytest.fixture()
def gamification_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def set_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    config.attributes["connection"] = engine
    command.upgrade(config, "head")

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


def create_user(db, username="learner"):
    user = User(
        username=username,
        email=f"{username}@example.com",
        password_hash="not-a-real-password-hash",
    )
    db.add(user)
    db.flush()
    db.add(UserStats(
        user_id=user.id,
        xp=0,
        hearts=5,
        current_streak=0,
        longest_streak=0,
        total_completed_lessons=0,
        gems=0,
        daily_goal=50,
    ))
    db.commit()
    return user


def test_first_learning_day_streak(gamification_db):
    user = create_user(gamification_db)
    stats = gamification_db.query(UserStats).filter_by(user_id=user.id).one()

    record_lesson_completion(gamification_db, stats, 20)

    assert stats.current_streak == 1
    assert stats.longest_streak == 1
    assert stats.last_activity_date == application_today()


def test_multiple_lessons_same_day_no_extra_streak(gamification_db):
    user = create_user(gamification_db)
    stats = gamification_db.query(UserStats).filter_by(user_id=user.id).one()
    stats.last_activity_date = application_today()
    stats.current_streak = 1
    stats.longest_streak = 1

    record_lesson_completion(gamification_db, stats, 20)

    assert stats.current_streak == 1
    assert gamification_db.query(DailyActivity).filter_by(
        user_id=user.id
    ).one().xp_earned == 20


def test_consecutive_and_missed_day_streak_rules(gamification_db):
    user = create_user(gamification_db)
    stats = gamification_db.query(UserStats).filter_by(user_id=user.id).one()

    stats.last_activity_date = application_today() - timedelta(days=1)
    stats.current_streak = 2
    stats.longest_streak = 2
    record_lesson_completion(gamification_db, stats, 20)
    assert stats.current_streak == 3

    stats.last_activity_date = application_today() - timedelta(days=3)
    record_lesson_completion(gamification_db, stats, 20)
    assert stats.current_streak == 1


def test_daily_xp_accumulates_and_duplicate_lesson_not_double_count(gamification_db):
    user = create_user(gamification_db)
    stats = gamification_db.query(UserStats).filter_by(user_id=user.id).one()

    record_lesson_completion(gamification_db, stats, 20)
    record_lesson_completion(gamification_db, stats, 20)

    activity = gamification_db.query(DailyActivity).filter_by(
        user_id=user.id
    ).one()
    assert activity.xp_earned == 40


def test_hearts_regenerate_up_to_maximum(gamification_db):
    user = create_user(gamification_db)
    stats = gamification_db.query(UserStats).filter_by(user_id=user.id).one()
    stats.hearts = 2

    regenerate_hearts(gamification_db, stats)
    assert stats.hearts <= 5

    stats.hearts = 10
    regenerate_hearts(gamification_db, stats)
    assert stats.hearts == 5


def test_leaderboard_orders_real_xp_and_ties(gamification_db):
    first = create_user(gamification_db, "first")
    second = create_user(gamification_db, "second")
    first_stats = gamification_db.query(UserStats).filter_by(user_id=first.id).one()
    second_stats = gamification_db.query(UserStats).filter_by(user_id=second.id).one()
    first_stats.xp = 100
    second_stats.xp = 100
    gamification_db.commit()

    leaderboard = get_leaderboard(gamification_db, 10)

    assert [entry["xp"] for entry in leaderboard] == [100, 100]
    assert [entry["rank"] for entry in leaderboard] == [1, 1]


def test_achievements_unlock_once(gamification_db):
    user = create_user(gamification_db)
    stats = gamification_db.query(UserStats).filter_by(user_id=user.id).one()
    stats.total_completed_lessons = 1
    stats.xp = 20
    gamification_db.commit()

    seed_achievements(gamification_db)
    gamification_db.commit()
    newly_awarded = evaluate_achievements(gamification_db, stats)

    assert any(item.code == "first_lesson" for item in newly_awarded)
    gamification_db.commit()
    assert gamification_db.query(UserAchievement).filter_by(
        user_id=user.id
    ).count() == 1

    again = evaluate_achievements(gamification_db, stats)
    assert again == []


def test_profile_returns_real_learner_information(gamification_db):
    user = create_user(gamification_db)
    stats = gamification_db.query(UserStats).filter_by(user_id=user.id).one()
    stats.xp = 60
    stats.total_completed_lessons = 2
    gamification_db.commit()

    profile = get_profile(gamification_db, user.id)

    assert profile["username"] == "learner"
    assert profile["xp"] == 60
    assert profile["total_completed_lessons"] == 2
    assert profile["daily_goal"] == 50
