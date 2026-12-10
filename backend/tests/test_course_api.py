import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from alembic import command
from alembic.config import Config
from pathlib import Path

from app.db.database import get_db
from app.main import app
from app.models import Course, Unit, Skill, Lesson, Exercise


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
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
    course = Course(
        title="English Basics",
        description="Learn essential English",
        source_language="Spanish",
        target_language="English",
        is_active=True,
    )
    db.add(course)
    db.flush()

    unit = Unit(
        title="Getting Started",
        description="First words",
        order=1,
        course_id=course.id,
    )
    db.add(unit)
    db.flush()

    skill = Skill(
        title="Greetings",
        description="Say hello",
        order=1,
        unit_id=unit.id,
    )
    db.add(skill)
    db.flush()

    lesson = Lesson(title="Hello and goodbye", order=1, skill_id=skill.id)
    db.add(lesson)
    db.flush()

    db.add(
        Exercise(
            question="How do you say hello?",
            exercise_type="multiple_choice",
            options=["Hello", "Goodbye"],
            correct_answer="Hello",
            explanation="Hello is a greeting.",
            order=1,
            lesson_id=lesson.id,
        )
    )
    db.commit()
    db.close()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_course_crud(client):
    response = client.post(
        "/courses",
        json={
            "title": "Travel English",
            "description": "English for trips",
            "source_language": "English",
            "target_language": "Spanish",
            "is_active": True,
        },
    )
    assert response.status_code == 201
    course = response.json()

    response = client.put(
        f"/courses/{course['id']}",
        json={
            "title": "Travel Phrases",
            "description": "Phrases for travel",
            "source_language": "English",
            "target_language": "Spanish",
            "is_active": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Travel Phrases"

    response = client.delete(f"/courses/{course['id']}")
    assert response.status_code == 204
    assert client.get(f"/courses/{course['id']}").status_code == 404


def test_duplicate_course_returns_conflict(client):
    response = client.post(
        "/courses",
        json={
            "title": "English Basics",
            "description": "Duplicate",
            "source_language": "Spanish",
            "target_language": "English",
        },
    )
    assert response.status_code == 409


def test_registration_regression(client):
    response = client.post(
        "/users/register",
        json={
            "username": "seed_test_user",
            "email": "seed_test_user@example.com",
            "password": "secure-password",
        },
    )
    assert response.status_code == 201
    assert response.json()["username"] == "seed_test_user"

    duplicate = client.post(
        "/users/register",
        json={
            "username": "seed_test_user",
            "email": "seed_test_user@example.com",
            "password": "secure-password",
        },
    )
    assert duplicate.status_code == 409
    assert "password_hash" not in response.json()


def test_user_stats_read_endpoint(client):
    registration = client.post(
        "/users/register",
        json={
            "username": "stats_test_user",
            "email": "stats_test@example.com",
            "password": "secure-password",
        },
    )
    assert registration.status_code == 201
    user_id = registration.json()["id"]

    response = client.get(f"/users/{user_id}/stats")
    assert response.status_code == 200
    assert response.json() == {
        "xp": 0,
        "hearts": 5,
        "current_streak": 0,
        "total_completed_lessons": 0,
        "gems": 0,
        "longest_streak": 0,
        "last_activity_date": None,
        "daily_goal": 50,
        "hearts_updated_at": None,
    }


def test_hierarchy_endpoints(client):
    course_id = client.get("/courses").json()[0]["id"]

    units = client.get(f"/courses/{course_id}/units")
    assert units.status_code == 200
    unit_id = units.json()[0]["id"]

    skills = client.get(f"/units/{unit_id}/skills")
    assert skills.status_code == 200
    skill_id = skills.json()[0]["id"]

    lessons = client.get(f"/skills/{skill_id}/lessons")
    assert lessons.status_code == 200
    lesson_id = lessons.json()[0]["id"]

    exercises = client.get(f"/lessons/{lesson_id}/exercises")
    assert exercises.status_code == 200
    exercise = exercises.json()[0]
    assert exercise["question"] == "How do you say hello?"
    assert "correct_answer" not in exercise


@pytest.mark.parametrize(
    ("path", "resource"),
    [
        ("courses/999", "Course"),
        ("units/999", "Unit"),
        ("skills/999", "Skill"),
        ("lessons/999", "Lesson"),
    ],
)
def test_missing_resources_return_404(client, path, resource):
    response = client.get(f"/{path}")
    assert response.status_code == 404
    assert response.json()["detail"] == f"{resource} not found"
