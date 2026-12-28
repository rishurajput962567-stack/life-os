# LIFE OS

**One AI. Your Entire Life.** A personal operating system across four dimensions: Mind, Body, Career and Finance.

## Product modules
- Mind: goals, tasks, habits and private journal entries
- Body: goals, tasks and habits for fitness and wellbeing
- Career: goals, milestones, tasks and habits for study, skills and projects
- Finance: goals, tasks, income and expense records
- Shared: authenticated account, personal dashboard, weekly progress and planner foundation

## Backend API
The FastAPI service lives in `api/`. It uses PostgreSQL in production (via Railway's `DATABASE_URL`) and SQLite for local development when no database URL is supplied.

Run the API locally:
```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://localhost:8000/docs` for interactive API documentation and `http://localhost:8000/health` for the health check.

### API routes
- `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`
- `GET /me`, `GET /dashboard`
- `GET|POST|DELETE /goals`
- `GET|POST /tasks`, `PATCH /tasks/{id}/complete`
- `GET|POST /habits`, `POST /habits/{id}/checkins`
- `GET|POST /journal`
- `GET|POST /finance/transactions`

Personal data endpoints require a bearer token. Passwords are hashed with Argon2; session tokens are random, stored as SHA-256 hashes, and expire after 30 days. Every personal-data query is scoped to the authenticated user.

## Streamlit prototype
Run the existing prototype locally:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
``

## Product status
The API and database are an early backend foundation. The current Streamlit prototype is not yet wired to the API. The planned immersive 3D/4D interface, AI model integration, complete CRUD flows, financial safeguards, migrations, automated tests, backups, data export/deletion, and production security review still need implementation before a broad public launch. Do not enter sensitive personal, medical or financial account credentials.
