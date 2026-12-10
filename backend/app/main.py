
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.db.database import engine

from app.models import (
    User,
    UserStats,
    Course,
    Unit,
    Skill,
    Lesson,
    Exercise,
    UserCourseProgress,
    UserSkillProgress,
    UserLessonProgress,
    UserExerciseProgress,
)
from app.routers.users import router as users_router
from app.routers.courses import router as courses_router
from app.routers.progress import router as progress_router
from app.routers.lesson_execution import router as lesson_execution_router
from app.routers.gamification import router as gamification_router

app = FastAPI(
    title="Duolingo Clone API",
    description="Backend API for a gamified language learning application",
    version="1.0.0",
)
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(users_router)
app.include_router(courses_router)
app.include_router(progress_router)
app.include_router(lesson_execution_router)
app.include_router(gamification_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to Duolingo Clone API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    with engine.connect() as connection:
        connection.execute(text("PRAGMA foreign_keys"))
        connection.execute(text("SELECT 1"))
    return {
        "status": "healthy",
        "service": "backend",
    }
