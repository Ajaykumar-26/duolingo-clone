# Lingua Path Learn Frontend

This Next.js App Router application provides the Lingua Path Learn dashboard, course learning path, interactive lesson player, profile, and leaderboard.

## Local Setup

```bash
npm install
cp .env.example .env.local
npm run dev
```

Open `http://localhost:3000`. The frontend uses `NEXT_PUBLIC_API_BASE_URL`, defaulting to `http://localhost:8000`.

## Validation

```bash
npm run lint
npm run build
```

The backend must be running before dashboard and learner data can load.
