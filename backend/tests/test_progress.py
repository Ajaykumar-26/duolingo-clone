from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import get_db
from app.db.seed import seed_database
from app.main import app
from app.models.user import User
from app.models.user_course_progress import UserCourseProgress
from app.models.user_lesson_progress import UserLessonProgress
from app.models.user_skill_progress import UserSkillProgress
from app.models.skill import Skill
from app.models.lesson import Lesson
from app.models.unit import Unit
from app.models.user_stats import UserStats
from app.models.user_stats import UserStats


@pytest.fixture()
def progress_setup():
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

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    alembic_config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    alembic_config.attributes["connection"] = engine
    command.upgrade(alembic_config, "head")

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    db = TestingSessionLocal()
    seed_database(db)
    user = User(
        username="progress_user",
        email="progress@example.com",
        password_hash="not-used-in-step-5",
    )
    db.add(user)
    db.flush()
    user_id = user.id
    db.add(UserStats(
        user_id=user_id,
        xp=0,
        hearts=5,
        current_streak=0,
        total_completed_lessons=0,
        gems=0,
    ))
    db.commit()
    db.close()

    with TestClient(app) as client:
        yield client, TestingSessionLocal, engine, user_id

    app.dependency_overrides.clear()
    engine.dispose()


def test_start_course_creates_progress_and_only_first_skill(progress_setup):
    client, TestingSessionLocal, _, user_id = progress_setup
    course_id = client.get("/courses").json()[0]["id"]

    response = client.post(f"/users/{user_id}/courses/{course_id}/start")
    assert response.status_code == 200

    db = TestingSessionLocal()
    assert db.query(UserCourseProgress).count() == 1
    assert db.query(UserSkillProgress).count() == 1
    skill_progress = db.query(UserSkillProgress).one()
    first_skill = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .filter(Unit.course_id == course_id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .first()
    )
    assert skill_progress.skill_id == first_skill.id
    db.close()


def test_start_course_is_idempotent(progress_setup):
    client, TestingSessionLocal, _, user_id = progress_setup
    course_id = client.get("/courses").json()[0]["id"]

    first = client.post(f"/users/{user_id}/courses/{course_id}/start")
    db = TestingSessionLocal()
    course_progress = db.query(UserCourseProgress).one()
    first_started_at = course_progress.started_at
    skill_progress = db.query(UserSkillProgress).one()
    first_unlocked_at = skill_progress.unlocked_at
    db.close()

    second = client.post(f"/users/{user_id}/courses/{course_id}/start")
    assert second.status_code == 200

    db = TestingSessionLocal()
    assert db.query(UserCourseProgress).count() == 1
    assert db.query(UserSkillProgress).count() == 1
    assert db.query(UserCourseProgress).one().started_at == first_started_at
    assert db.query(UserSkillProgress).one().unlocked_at == first_unlocked_at
    db.close()


def test_different_users_have_independent_progress(progress_setup):
    client, TestingSessionLocal, _, user_id = progress_setup
    course_id = client.get("/courses").json()[0]["id"]

    db = TestingSessionLocal()
    second_user = User(
        username="second_progress_user",
        email="second_progress@example.com",
        password_hash="not-used-in-step-5",
    )
    db.add(second_user)
    db.commit()
    second_user_id = second_user.id
    db.close()

    assert client.post(f"/users/{user_id}/courses/{course_id}/start").status_code == 200
    db = TestingSessionLocal()
    assert db.query(UserCourseProgress).filter_by(user_id=user_id).count() == 1
    assert db.query(UserCourseProgress).filter_by(user_id=second_user_id).count() == 0
    db.close()


def test_unstarted_course_returns_zero_and_read_does_not_create(progress_setup):
    client, TestingSessionLocal, _, user_id = progress_setup
    course_id = client.get("/courses").json()[0]["id"]

    response = client.get(f"/users/{user_id}/courses/{course_id}/progress")
    assert response.status_code == 200
    assert response.json()["started"] is False
    assert response.json()["completed_lessons"] == 0
    assert response.json()["total_lessons"] == 12
    assert response.json()["completion_percentage"] == 0.0

    db = TestingSessionLocal()
    assert db.query(UserCourseProgress).count() == 0
    assert db.query(UserSkillProgress).count() == 0
    assert db.query(UserLessonProgress).count() == 0
    db.close()


def test_completed_skill_is_calculated_from_lesson_rows(progress_setup):
    client, TestingSessionLocal, _, user_id = progress_setup
    course_id = client.get("/courses").json()[0]["id"]
    client.post(f"/users/{user_id}/courses/{course_id}/start")

    db = TestingSessionLocal()
    first_skill = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .filter(Unit.course_id == course_id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .first()
    )
    lessons = db.query(Lesson).filter(Lesson.skill_id == first_skill.id).all()
    for lesson in lessons:
        db.add(UserLessonProgress(user_id=user_id, lesson_id=lesson.id))
    db.commit()
    skill_id = first_skill.id
    db.close()

    response = client.get(f"/users/{user_id}/skills/{skill_id}/progress")
    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert response.json()["completed_lessons"] == 2
    assert response.json()["total_lessons"] == 2
    assert response.json()["completion_percentage"] == 100.0


def test_skill_and_lesson_unlock_order(progress_setup):
    client, TestingSessionLocal, _, user_id = progress_setup
    course_id = client.get("/courses").json()[0]["id"]
    client.post(f"/users/{user_id}/courses/{course_id}/start")

    db = TestingSessionLocal()
    skills = (
        db.query(Skill)
        .join(Skill.unit)
        .all()
    )
    skills = sorted(skills, key=lambda skill: (skill.unit.order, skill.order, skill.id))
    first_skill = skills[0]
    second_skill = skills[1]

    first_lessons = db.query(Lesson).filter(Lesson.skill_id == first_skill.id).order_by(Lesson.order).all()
    second_skill_first_lesson = (
        db.query(Lesson)
        .filter(Lesson.skill_id == second_skill.id)
        .order_by(Lesson.order, Lesson.id)
        .first()
    )
    second_skill_first_lesson_id = second_skill_first_lesson.id
    first_lesson_id = first_lessons[0].id
    second_lesson_id = first_lessons[1].id
    second_skill_id = second_skill.id
    db.add(UserLessonProgress(user_id=user_id, lesson_id=first_lessons[0].id))
    db.commit()
    db.close()

    lessons_response = client.get(f"/users/{user_id}/courses/{course_id}/lessons")
    statuses = {
        item["lesson_id"]: item["status"]
        for item in lessons_response.json()["lessons"]
    }
    assert statuses[first_lesson_id] == "completed"
    assert statuses[second_lesson_id] == "available"
    assert statuses[second_skill_first_lesson_id] == "locked"

    db = TestingSessionLocal()
    db.add(UserLessonProgress(user_id=user_id, lesson_id=second_lesson_id))
    db.commit()
    db.add(UserSkillProgress(user_id=user_id, skill_id=second_skill_id))
    db.commit()
    db.close()

    second_response = client.get(f"/users/{user_id}/skills/{second_skill_id}/progress")
    assert second_response.status_code == 200
    assert second_response.json()["status"] == "available"


def test_missing_users_and_content_return_404(progress_setup):
    client, _, _, _ = progress_setup
    assert client.post("/users/999/courses/1/start").status_code == 404
    assert client.get("/users/1/courses/999/progress").status_code == 404
    assert client.get("/users/999/units/1/progress").status_code == 404
    assert client.get("/users/999/skills/1/progress").status_code == 404
    assert client.get("/users/999/courses/1/lessons").status_code == 404


def test_content_deletion_is_rejected_when_progress_exists(progress_setup):
    client, _, _, user_id = progress_setup
    course_id = client.get("/courses").json()[0]["id"]
    assert client.post(f"/users/{user_id}/courses/{course_id}/start").status_code == 200
    response = client.delete(f"/courses/{course_id}")
    assert response.status_code == 409


def test_sqlalchemy_connection_enforces_foreign_keys(progress_setup):
    _, _, engine, _ = progress_setup
    with engine.connect() as connection:
        assert connection.execute(text("PRAGMA foreign_keys")).scalar() == 1
