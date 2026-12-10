# Lingua Path Learn

Lingua Path Learn is a full-stack language-learning application inspired by Duolingo-style learning paths. It includes course navigation, interactive exercises, persistent learner progress, XP, hearts, streaks, daily goals, achievements, and a leaderboard.

## Live Demo & Deployment

- **Live Application:** [Open Lingua Path Learn](https://duolingo-clone-nu-virid.vercel.app)
- **GitHub Repository:** [Ajaykumar-26/duolingo-clone](https://github.com/Ajaykumar-26/duolingo-clone)
- **Backend API:** [Render API](https://duolingo-clone-s03u.onrender.com)
- **API Documentation:** [Swagger UI](https://duolingo-clone-s03u.onrender.com/docs)
- **Backend Health Check:** [Check backend health](https://duolingo-clone-s03u.onrender.com/health)

The frontend is deployed on Vercel, the FastAPI backend is deployed on Render, and the application uses SQLite for its database.

```text
User -> Vercel (Next.js Frontend) -> Render (FastAPI Backend) -> SQLite Database
```

**Database persistence note:** The current Render free deployment uses ephemeral storage. SQLite data stored there may be lost when the service restarts or is redeployed. Do not treat the live database as durable storage.

## Features

- Learner registration
- English Basics seeded course
- Three-unit, six-skill learning hierarchy
- Six exercise types
- Backend-validated answers
- Persistent lesson and exercise completion
- XP, hearts, streaks, longest streak, and daily XP
- Skill and lesson unlocking
- Achievement badges
- Weekly-style total-XP leaderboard
- Responsive Next.js dashboard, profile, and leaderboard

## Technology

### Frontend

- Next.js 16 App Router
- React 19
- TypeScript
- Tailwind CSS
- Zustand
- Framer Motion
- Lucide React

### Backend

- Python 3
- FastAPI
- SQLAlchemy
- Pydantic
- Alembic
- SQLite development database
- pwdlib with Argon2 password hashing

## Architecture

```text
Next.js Page
  -> Component
  -> API Client
  -> FastAPI Router
  -> Service
  -> SQLAlchemy Model
  -> SQLite database
```

## Project Structure

```text
backend/
  app/
    core/
    db/
    models/
    routers/
    schemas/
    services/
    main.py
  migrations/
  tests/
  alembic.ini
  duolingo.db

frontend/
  src/
    app/
    components/
    lib/
    stores/
    types/
  public/
```

## Database Design

Core content hierarchy:

```text
Course -> Unit -> Skill -> Lesson -> Exercise
```

Learner progress is stored in:

- `user_course_progress`
- `user_skill_progress`
- `user_lesson_progress`
- `user_exercise_progress`
- `daily_activity`
- `achievements`
- `user_achievements`

`UserStats` stores aggregate values including XP, hearts, gems, streaks, completed lesson count, and daily goal.

## Local Setup on macOS

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload --port 8000
```

Backend API documentation:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
- Health check: `http://localhost:8000/health`

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## Environment Variables

### Backend

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./duolingo.db` | SQLAlchemy database URL |
| `CORS_ALLOWED_ORIGINS` | Localhost frontend origins | Comma-separated allowed origins |
| `APP_TIMEZONE` | `Asia/Kolkata` | Calendar-day timezone |
| `HEART_RECOVERY_MINUTES` | `30` | Heart regeneration interval |

Example:

```env
DATABASE_URL=sqlite:///./duolingo.db
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
APP_TIMEZONE=Asia/Kolkata
HEART_RECOVERY_MINUTES=30
```

### Frontend

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Database Migrations

Run migrations from the backend directory:

```bash
cd backend
alembic upgrade head
alembic current
alembic history
```

Create a new migration after changing SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe schema change"
alembic upgrade head
```

Do not use `Base.metadata.create_all()` as a migration mechanism. Existing databases must be upgraded with Alembic.

## Seed Data

```bash
cd backend
python -m app.db.seed
```

The seed operation is repeatable and does not remove learner progress.

## Application Routes

### Frontend

- `/` — Course dashboard
- `/course/[courseId]` — Learning path
- `/lesson/[lessonId]` — Interactive lesson player
- `/profile` — Learner profile
- `/leaderboard` — XP leaderboard

### Main Backend APIs

- `POST /users/register`
- `GET /users/{user_id}/stats`
- `GET /courses`
- `GET /courses/{course_id}/units`
- `GET /units/{unit_id}/skills`
- `GET /skills/{skill_id}/lessons`
- `POST /users/{user_id}/courses/{course_id}/start`
- `GET /users/{user_id}/courses/{course_id}/progress`
- `POST /users/{user_id}/lessons/{lesson_id}/submit`
- `GET /users/{user_id}/daily-goal`
- `GET /users/{user_id}/hearts`
- `GET /leaderboard`
- `GET /users/{user_id}/profile`

## Testing

Backend:

```bash
cd backend
./venv/bin/python -m compileall -q app migrations tests
./venv/bin/pytest -q
./venv/bin/alembic current
```

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

## Backup and Restore

Create a SQLite backup before migration or manual maintenance:

```bash
cd backend
python3 - <<'PY'
import sqlite3

source = sqlite3.connect("duolingo.db")
destination = sqlite3.connect("duolingo.db.backup")
with destination:
    source.backup(destination)
destination.close()
source.close()
PY
```

Restore requires stopping the backend and replacing the target database with a verified backup copy.

## Screenshots

### Dashboard

<!-- Add `docs/screenshots/dashboard.png` after capturing the running application. -->
`Screenshot placeholder: dashboard.png`

### Course Learning Path

<!-- Add `docs/screenshots/learning-path.png` after capturing the running application. -->
`Screenshot placeholder: learning-path.png`

### Interactive Lesson

<!-- Add `docs/screenshots/lesson-player.png` after capturing the running application. -->
`Screenshot placeholder: lesson-player.png`

### Profile and Leaderboard

<!-- Add `docs/screenshots/profile.png` and `docs/screenshots/leaderboard.png` after capturing them. -->
`Screenshot placeholders: profile.png, leaderboard.png`

## Known Limitations

- Authentication and JWT are not implemented.
- The frontend currently uses a centralized temporary learner ID.
- SQLite is suitable for local development but not strongly recommended for multi-instance production deployment.
- Daily XP history cannot be reconstructed for lesson completions completed before that feature was added.
- Heart regeneration is server-driven but has no browser push notification mechanism.
- The lesson player is connected to backend APIs but no separate frontend test framework is included.

## Future Improvements

- Implement secure registration, login, sessions or JWT, and authenticated current-user routing.
- Replace the temporary learner ID in the frontend.
- Add automated browser end-to-end tests.
- Add practice sessions and configurable heart-refill actions.
- Add historical daily XP charts and deeper streak analytics.

## License

A license has not yet been selected. Ask for explicit approval before adding one to this public repository.

## Deployment Notes

### Render + SQLite

SQLite remains the database in production. Configure a Render persistent disk:

1. Create a Render Persistent Disk.
2. Mount it at `/var/data`.
3. Set `SQLITE_DATABASE_PATH=/var/data/duolingo.db`.
4. Set `CORS_ALLOWED_ORIGINS` to the public Vercel frontend origin.
5. Optionally set `APP_TIMEZONE` and `HEART_RECOVERY_MINUTES`.
6. Run `alembic upgrade head` before or during deployment startup.

Render disk availability and size-based pricing depend on the current Render plan. Do not store the production SQLite file in `/tmp` or the ephemeral application filesystem.

The included [Render blueprint](/Users/ajaykumar/duolingo-clone/backend/render.yaml) defines the persistent disk, `/var/data` mount, migration pre-deploy command, health check, and Uvicorn startup command.

Recommended Render environment variables:

```env
SQLITE_DATABASE_PATH=/var/data/duolingo.db
CORS_ALLOWED_ORIGINS=https://your-app.vercel.app
APP_TIMEZONE=Asia/Kolkata
HEART_RECOVERY_MINUTES=30
```

Run FastAPI with:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Vercel

Set the production frontend environment variable:

```env
NEXT_PUBLIC_API_BASE_URL=https://your-render-service.onrender.com
```

Do not use `http://localhost:8000` for production Vercel deployments. The frontend will return a configuration error instead of silently using localhost.

- Do not commit `.env`, `.env.local`, SQLite databases, database backups, virtual environments, or credentials.

## Security and Authentication Note

Passwords are hashed with Argon2 through pwdlib and password hashes are not returned by response schemas.

The current learner-ID routes are temporary development identifiers. They are not authentication. Before production use, implement login, secure session or token handling, and derive the current user from the authenticated identity instead of trusting a URL user ID.
