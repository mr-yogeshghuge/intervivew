# Staging deployment

Deploy to staging only until authentication, migrations, security and privacy workflows are complete.

## Render API and PostgreSQL
1. Connect GitHub to Render.
2. Create a Blueprint from this repository and choose branch feature/initial-mvp.
3. Review service/database region, plan and pricing from render.yaml.
4. Replace CORS_ORIGINS with the exact Vercel frontend origin.
5. Deploy and test https://YOUR-API/health and /docs.

## Vercel frontend
1. Import this repository into Vercel.
2. Set Root Directory to apps/web.
3. Set NEXT_PUBLIC_API_URL to the Render API HTTPS URL.
4. Deploy and copy the Vercel domain.
5. Set Render CORS_ORIGINS to that exact domain and redeploy the API.

## Local development
API: cd apps/api; python3 -m venv .venv; source .venv/bin/activate; pip install -r requirements.txt; uvicorn app.main:app --reload --port 8000
Web: cd apps/web; npm install; cp .env.example .env.local; npm run dev

## Not production-ready
Authentication, role permissions, invitation expiry/revocation, AI evaluation, speech/video, browser integrity tools, Alembic migrations, rate limits, automated tests, privacy/retention, backups and recovery are not implemented. Do not use real candidate data or automated hiring decisions.
