from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import get_db
from app.db.seed import seed_database
from app.main import app
from app.models.exercise import Exercise
from app.models.lesson import Lesson
from app.models.skill import Skill
from app.models.unit import Unit
from app.models.user import User
from app.models.user_stats import UserStats
from app.models.user_course_progress import UserCourseProgress
from app.models.user_exercise_progress import UserExerciseProgress
from app.models.user_lesson_progress import UserLessonProgress
from app.models.user_skill_progress import UserSkillProgress


@pytest.fixture()
def lesson_setup():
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
        username="lesson_user",
        email="lesson@example.com",
        password_hash="not-used-in-step-6",
    )
    db.add(user)
    db.flush()
    db.add(UserStats(
        user_id=user.id,
        xp=0,
        hearts=5,
        current_streak=0,
        total_completed_lessons=0,
        gems=0,
    ))
    db.commit()
    user_id = user.id
    db.close()

    with TestClient(app) as client:
        yield client, TestingSessionLocal, engine, user_id

    app.dependency_overrides.clear()
    engine.dispose()


def first_lesson_and_exercise(TestingSessionLocal):
    db = TestingSessionLocal()
    first_skill = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .first()
    )
    lesson = (
        db.query(Lesson)
        .filter(Lesson.skill_id == first_skill.id)
        .order_by(Lesson.order, Lesson.id)
        .first()
    )
    exercise = (
        db.query(Exercise)
        .filter(Exercise.lesson_id == lesson.id)
        .order_by(Exercise.order, Exercise.id)
        .first()
    )
    result = first_skill.id, lesson.id, exercise.id
    db.close()
    return result


def exercise_answer(exercise):
    if exercise.exercise_type == "matching_pairs":
        return dict(exercise.options)
    if exercise.exercise_type == "word_bank" and isinstance(exercise.correct_answer, str):
        return exercise.correct_answer.split()
    return exercise.correct_answer


def submit(client, user_id, lesson_id, exercise_id, answer):
    return client.post(
        f"/users/{user_id}/lessons/{lesson_id}/submit",
        json={
            "exercise_id": exercise_id,
            "answer": answer,
        },
    )


def start_first_course(client, TestingSessionLocal, user_id):
    db = TestingSessionLocal()
    course_id = db.query(Unit).order_by(Unit.id).first().course_id
    db.close()
    response = client.post(f"/users/{user_id}/courses/{course_id}/start")
    assert response.status_code == 200
    return course_id


def test_correct_answer_and_correct_answer_is_not_exposed(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    course_id = start_first_course(client, TestingSessionLocal, user_id)
    _, lesson_id, exercise_id = first_lesson_and_exercise(TestingSessionLocal)

    db = TestingSessionLocal()
    exercise = db.query(Exercise).filter(Exercise.id == exercise_id).one()
    answer = exercise_answer(exercise)
    db.close()

    response = submit(client, user_id, lesson_id, exercise_id, answer)
    assert response.status_code == 200
    body = response.json()
    assert body["is_correct"] is True
    assert body["exercise_id"] == exercise_id
    assert body["current_hearts"] == 5
    assert body["lesson_completed"] is False
    assert body["completed_exercises"] == 1
    assert body["total_exercises"] == 6
    assert "correct_answer" not in body


def test_incorrect_answer_deducts_one_heart(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)
    _, lesson_id, exercise_id = first_lesson_and_exercise(TestingSessionLocal)

    response = submit(client, user_id, lesson_id, exercise_id, "definitely wrong")
    assert response.status_code == 200
    body = response.json()
    assert body["is_correct"] is False
    assert body["current_hearts"] == 4
    assert body["awarded_xp"] == 0

    db = TestingSessionLocal()
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).one()
    assert stats.hearts == 4
    db.close()


def test_hearts_cannot_become_negative(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)
    _, lesson_id, exercise_id = first_lesson_and_exercise(TestingSessionLocal)

    db = TestingSessionLocal()
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).one()
    stats.hearts = 1
    db.commit()
    db.close()

    response = submit(client, user_id, lesson_id, exercise_id, "wrong")
    assert response.status_code == 200
    assert response.json()["current_hearts"] == 0

    db = TestingSessionLocal()
    assert db.query(UserStats).filter(UserStats.user_id == user_id).one().hearts == 0
    db.close()


def test_cannot_submit_when_hearts_are_zero(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)
    _, lesson_id, exercise_id = first_lesson_and_exercise(TestingSessionLocal)

    db = TestingSessionLocal()
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).one()
    stats.hearts = 0
    db.commit()
    db.close()

    response = submit(client, user_id, lesson_id, exercise_id, "wrong")
    assert response.status_code == 409


def test_exercise_must_belong_to_submitted_lesson(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)
    _, lesson_id, _ = first_lesson_and_exercise(TestingSessionLocal)

    db = TestingSessionLocal()
    other_exercise = (
        db.query(Exercise)
        .filter(Exercise.lesson_id != lesson_id)
        .order_by(Exercise.id)
        .first()
    )
    other_exercise_id = other_exercise.id
    db.close()

    response = submit(client, user_id, lesson_id, other_exercise_id, "wrong")
    assert response.status_code == 404


def test_course_must_be_started(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    _, lesson_id, exercise_id = first_lesson_and_exercise(TestingSessionLocal)

    response = submit(client, user_id, lesson_id, exercise_id, "wrong")
    assert response.status_code == 409


def test_locked_lesson_and_skill_cannot_be_attempted(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)

    db = TestingSessionLocal()
    first_skill = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .first()
    )
    lessons = (
        db.query(Lesson)
        .filter(Lesson.skill_id == first_skill.id)
        .order_by(Lesson.order)
        .all()
    )
    second_lesson = lessons[1]
    exercise = (
        db.query(Exercise)
        .filter(Exercise.lesson_id == second_lesson.id)
        .order_by(Exercise.order)
        .first()
    )
    second_lesson_id = second_lesson.id
    exercise_id = exercise.id
    db.close()

    assert submit(client, user_id, second_lesson_id, exercise_id, "wrong").status_code == 409

    db = TestingSessionLocal()
    second_skill = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .offset(1)
        .first()
    )
    second_skill_lesson = (
        db.query(Lesson)
        .filter(Lesson.skill_id == second_skill.id)
        .order_by(Lesson.order)
        .first()
    )
    second_skill_exercise = (
        db.query(Exercise)
        .filter(Exercise.lesson_id == second_skill_lesson.id)
        .order_by(Exercise.order)
        .first()
    )
    db.close()

    assert submit(
        client,
        user_id,
        second_skill_lesson.id,
        second_skill_exercise.id,
        "wrong",
    ).status_code == 409


def test_lesson_completion_awards_xp_once_and_unlocks_next_lesson(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)
    _, lesson_id, _ = first_lesson_and_exercise(TestingSessionLocal)

    db = TestingSessionLocal()
    exercises = (
        db.query(Exercise)
        .filter(Exercise.lesson_id == lesson_id)
        .order_by(Exercise.order)
        .all()
    )
    exercise_answers = [(item.id, exercise_answer(item)) for item in exercises]
    db.close()

    final_response = None
    for index, (exercise_id, answer) in enumerate(exercise_answers):
        response = submit(client, user_id, lesson_id, exercise_id, answer)
        assert response.status_code == 200
        final_response = response.json()

    assert final_response["lesson_completed"] is True
    assert final_response["awarded_xp"] == 20
    assert final_response["total_xp"] == 20
    assert final_response["next_lesson_id"] is not None

    db = TestingSessionLocal()
    assert db.query(UserLessonProgress).filter_by(
        user_id=user_id,
        lesson_id=lesson_id,
    ).count() == 1
    stats = db.query(UserStats).filter(UserStats.user_id == user_id).one()
    assert stats.xp == 20
    assert stats.total_completed_lessons == 1
    db.close()

    repeated = submit(
        client,
        user_id,
        lesson_id,
        exercise_answers[0][0],
        exercise_answers[0][1],
    )
    assert repeated.status_code == 409


def test_completing_skill_lesson_unlocks_next_skill(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)

    db = TestingSessionLocal()
    first_skill = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .first()
    )
    skill_lessons = (
        db.query(Lesson)
        .filter(Lesson.skill_id == first_skill.id)
        .order_by(Lesson.order, Lesson.id)
        .all()
    )
    second_skill = (
        db.query(Skill)
        .join(Unit, Skill.unit_id == Unit.id)
        .order_by(Unit.order, Skill.order, Skill.id)
        .offset(1)
        .first()
    )
    lesson_exercises = []
    for lesson in skill_lessons:
        exercises = (
            db.query(Exercise)
            .filter(Exercise.lesson_id == lesson.id)
            .order_by(Exercise.order)
            .all()
        )
        lesson_exercises.append(
            (lesson.id, [(item.id, exercise_answer(item)) for item in exercises])
        )
    second_skill_id = second_skill.id
    db.close()

    final_response = None
    for lesson_id, answers in lesson_exercises:
        for exercise_id, answer in answers:
            final_response = submit(
                client,
                user_id,
                lesson_id,
                exercise_id,
                answer,
            ).json()

    assert final_response["lesson_completed"] is True
    assert final_response["next_unlocked_skill_id"] == second_skill_id

    db = TestingSessionLocal()
    assert db.query(UserSkillProgress).filter_by(
        user_id=user_id,
        skill_id=second_skill_id,
    ).count() == 1
    db.close()


def test_users_cannot_access_other_users_progress(lesson_setup):
    client, TestingSessionLocal, _, user_id = lesson_setup
    start_first_course(client, TestingSessionLocal, user_id)

    db = TestingSessionLocal()
    other_user = User(
        username="other_lesson_user",
        email="other_lesson@example.com",
        password_hash="not-used",
    )
    db.add(other_user)
    db.flush()
    db.add(UserStats(
        user_id=other_user.id,
        xp=0,
        hearts=5,
        current_streak=0,
        total_completed_lessons=0,
        gems=0,
    ))
    db.commit()
    other_user_id = other_user.id
    db.close()

    _, lesson_id, exercise_id = first_lesson_and_exercise(TestingSessionLocal)
    response = submit(client, other_user_id, lesson_id, exercise_id, "wrong")
    assert response.status_code == 409
