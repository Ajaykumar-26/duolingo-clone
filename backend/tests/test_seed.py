import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from alembic import command
from alembic.config import Config
from pathlib import Path

from app.db.seed import seed_database
from app.models.course import Course
from app.models.unit import Unit
from app.models.skill import Skill
from app.models.lesson import Lesson
from app.models.exercise import Exercise


@pytest.fixture()
def db():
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

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_seed_creates_required_hierarchy(db):
    counts = seed_database(db)

    assert counts == {
        "courses": 1,
        "units": 3,
        "skills": 6,
        "lessons": 12,
        "exercises": 72,
    }

    course = db.query(Course).one()
    assert course.title == "English Basics"
    assert course.source_language == "Telugu"
    assert course.target_language == "English"

    units = db.query(Unit).order_by(Unit.order).all()
    assert [unit.title for unit in units] == [
        "Getting Started",
        "Everyday Words",
        "Simple Conversations",
    ]

    skills = db.query(Skill).all()
    assert {skill.title for skill in skills} == {
        "Greetings",
        "Introductions",
        "Common Expressions",
        "Numbers",
        "Food and Drinks",
        "Everyday Questions",
    }


def test_each_skill_lesson_and_exercise_requirements(db):
    seed_database(db)

    skills = db.query(Skill).all()
    assert len(skills) == 6

    exercise_types = set()
    for skill in skills:
        assert len(skill.lessons) >= 2
        for lesson in skill.lessons:
            assert len(lesson.exercises) >= 5
            exercise_types.update(
                exercise.exercise_type
                for exercise in lesson.exercises
            )

    assert exercise_types == {
        "multiple_choice",
        "translation",
        "word_bank",
        "fill_in_the_blank",
        "matching_pairs",
        "type_answer",
    }


def test_seed_is_idempotent(db):
    first_counts = seed_database(db)
    second_counts = seed_database(db)

    assert first_counts == second_counts
    assert db.query(Course).count() == 1
    assert db.query(Unit).count() == 3
    assert db.query(Skill).count() == 6
    assert db.query(Lesson).count() == 12
    assert db.query(Exercise).count() == 72


def test_seed_does_not_expose_answers_in_api_shape():
    exercise_fields = set(
        field
        for field in __import__(
            "app.schemas.exercise",
            fromlist=["ExerciseResponse"],
        ).ExerciseResponse.model_fields
    )
    assert "correct_answer" not in exercise_fields
