# Intervivew — AI Interview Platform

Initial full-stack MVP foundation.

## Stack
- Next.js + React + TypeScript frontend
- FastAPI + SQLAlchemy API
- SQLite locally; PostgreSQL using DATABASE_URL when hosted

## Run API
```bash
cd apps/api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## Run frontend
In another terminal:
```bash
cd apps/web
npm install
cp .env.example .env.local
npm run dev
```
Open http://localhost:3000.

## Staging deployment
See docs/DEPLOYMENT.md. Deploy API + PostgreSQL on Render and frontend on Vercel. Configure NEXT_PUBLIC_API_URL and CORS_ORIGINS.

## MVP limitations
This is not production-ready. Authentication, roles, invitation tokens, AI/LLM evaluation, speech/video, browser integrity tooling, migrations, rate limits, automated tests, privacy/retention controls and backup/recovery are not implemented. The demo answer indicator is based on answer length, not skill or competence. Do not use real candidate data or automated hiring decisions.
