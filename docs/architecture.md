# Lingua Path Learn Architecture

## Overview

Lingua Path Learn uses a Next.js frontend and a FastAPI backend. Next.js renders the learner-facing routes and communicates with FastAPI over HTTP. FastAPI validates requests, executes progress and lesson rules, and reads or writes learner state through SQLAlchemy.

## Architecture Diagram

```mermaid
flowchart LR
    Browser["Browser / Next.js UI"]
    Next["Next.js App Router"]
    APIClient["Centralized API Client"]
    FastAPI["FastAPI Routers"]
    Services["Python Business Services"]
    ORM["SQLAlchemy ORM"]
    DB[("SQLite Development Database")]

    Browser --> Next
    Next --> APIClient
    APIClient --> FastAPI
    FastAPI --> Services
    Services --> ORM
    ORM --> DB
```

## Frontend

The frontend uses:

- Next.js App Router for `/`, `/course/[courseId]`, `/lesson/[lessonId]`, `/profile`, and `/leaderboard`
- React and TypeScript for presentation and state
- Zustand for temporary learner and lesson-session state
- Framer Motion for transitions and completion feedback
- Lucide React for icons

The centralized API client stores the backend URL and converts HTTP failures into typed application errors. Frontend components do not access SQLite or calculate answer correctness.

## Backend

The backend uses:

- FastAPI routers for HTTP routes and status codes
- Pydantic schemas for request and response validation
- Service modules for progress, lesson execution, and gamification rules
- SQLAlchemy models for relational data
- Alembic migrations for every schema change

## Content Hierarchy

```text
Course
  -> Unit
    -> Skill
      -> Lesson
        -> Exercise
```

Lesson and exercise content is seeded in SQLite and read by the frontend through course and hierarchy APIs.

## Learner Progress

The backend records:

- `UserCourseProgress`
- `UserSkillProgress`
- `UserLessonProgress`
- `UserExerciseProgress`

Unique constraints prevent duplicate progress rows. Unlock and availability rules are calculated from course ordering and completed lesson records. The frontend consumes these statuses rather than inventing unlock logic.

## Lesson Submission

The lesson player sends exercise ID and an exercise-specific answer to FastAPI. The backend:

1. Verifies the user, lesson, exercise, course start, skill unlock, lesson availability, and hearts.
2. Validates the answer against the database.
3. Deducts one heart for an incorrect answer.
4. Stores a correctly answered exercise.
5. Creates lesson completion and awards XP when every exercise is complete.
6. Unlocks the next lesson or skill where applicable.

The frontend never sees or calculates `Exercise.correct_answer`.

## Gamification

`UserStats` stores total XP, hearts, gems, current and longest streak, last activity date, and daily goal.

Daily activity stores XP earned by user and calendar date. Streak and achievement updates happen during successful lesson completion. Achievement definitions and earned-achievement records are stored separately.

The leaderboard reads real `UserStats.xp` values and ranks users consistently. The profile reads backend progress, daily goal, heart, streak, course completion, and achievement data.

## Database Configuration

Development uses SQLite. `DATABASE_URL` is configurable for another SQLAlchemy-compatible database. Alembic is the source of truth for schema changes. Foreign-key enforcement is enabled for SQLite connections.

## Authentication Limitation

The current temporary architecture uses a learner ID in URLs and in frontend configuration. It does not implement secure authentication or authorization. Before production, a login/session or JWT system must derive the authenticated user and prevent URL-supplied user IDs from accessing another learner's data.
