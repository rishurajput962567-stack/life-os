# LIFE OS

**One workspace. Your entire life.** A personal life operating system across four dimensions: Mind, Body, Career and Finance. The live-AI planner is a future direction; the current planner uses curated templates.

## Live application
- App: https://life-os-production-fa7393c1.up.railway.app
- API: https://life-os-api-production-8f5412c1.up.railway.app
- API docs: https://life-os-api-production-8f5412c1.up.railway.app/docs
- Health: https://life-os-api-production-8f5412c1.up.railway.app/health

## Four life dimensions
- **Mind:** goals, actions, habits, mood and private journal reflections
- **Body:** fitness and wellbeing goals, actions, habit check-ins, workout logs, weekly training summaries and logged-weight personal bests
- **Career:** study, skill-building, skill levels, weekly learning hours, projects, goals and actions
- **Finance:** manual income/expense tracking, monthly category budgets, spending analytics, savings goals and financial actions

## Organic launch and beta acquisition
See [`marketing/launch-kit.md`](marketing/launch-kit.md) for truthful product positioning, English/Hinglish launch posts, moderator-permission outreach, community prospects and a 7-day organic acquisition plan. See [`marketing/beta-launch-operations.md`](marketing/beta-launch-operations.md) for tester onboarding, feedback questions, daily metrics and release gates. The initial goal is to recruit and learn from 20 beta testers before spending on paid ads.

## Product experience
The Streamlit app uses a dark, 3D-inspired interface with perspective cards and a time-based daily timeline. It includes account registration/login, a cross-dimension overview, dimension workspaces, a template-based goal-to-action planner, and a weekly review.

## Backend
FastAPI + SQLAlchemy + PostgreSQL on Railway. Local development falls back to SQLite if `DATABASE_URL` is not configured.

Core API:
- `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`
- `GET /account/export`, `DELETE /account` (authenticated personal-data export and permanent account deletion)
- `GET /billing/plans`, `GET /billing/me`, `POST /billing/checkout`, `POST /billing/verify`, `POST /billing/cancel`, `POST /billing/webhook` (Razorpay subscription checkout and signed webhook processing)
- `GET /me`, `GET /dashboard`, `GET /weekly-review`
- `GET|POST|PATCH|DELETE /goals`
- `GET|POST|PATCH|DELETE /tasks`, `PATCH /tasks/{id}/complete`
- `GET|POST|PATCH|DELETE /habits`, `POST /habits/{id}/checkins`
- `GET|POST|PATCH|DELETE /journal`
- `GET|POST|PATCH|DELETE /finance/transactions`
- `GET|POST|PATCH|DELETE /body/workouts`
- `GET|POST|PATCH|DELETE /career/skills`
- `GET|POST|DELETE /finance/budgets`, `GET|POST|PATCH|DELETE /finance/savings`, `GET /finance/analytics?month=YYYY-MM`

Personal-data routes require a bearer token. Passwords are hashed with Argon2. Session tokens are random, stored as SHA-256 hashes and expire after 30 days. Queries are scoped to the authenticated user.

## Database operations
See [`docs/database-operations.md`](docs/database-operations.md) for migrations and PostgreSQL operations, and [`docs/free-operations.md`](docs/free-operations.md) for zero-budget uptime checks, manual backups, restore steps and launch gates. Backups remain manual until a scheduled backup and restore drill are configured and verified.

## API regression tests
From the repository root, run `cd api && pip install -r requirements-dev.txt && pytest -q`. GitHub Actions runs the same suite on API changes. Tests use an isolated SQLite database and do not connect to production.

## Local setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The Streamlit app uses `LIFE_OS_API_URL` to locate the API; it defaults to the deployed Railway API URL. For API development:
```bash
cd api
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload
```

## Important limitations before a public SaaS launch
The current planner uses fixed starter templates, not a connected AI model. The interface is 3D-inspired rather than a full WebGL 3D world. The overview's four dimension cards are interactive navigation shortcuts. Finance is a manual tracker, not connected to banks or payment providers. Email verification and password reset still need a verified email-delivery provider. Formal Alembic migrations are now included; run `alembic upgrade head` from the `api/` directory before starting a fresh deployment. Monitored backups, a tested restore, and an independent security review are still required before a broad public launch. An isolated API regression suite runs in GitHub Actions for pushes and pull requests affecting the API. GitHub CodeQL performs scheduled and push/PR Python security analysis, and Dependabot checks Python and GitHub Actions dependencies weekly. The planner remains template-based until an AI provider and secured API key are configured. Notifications require an external provider. Razorpay subscription checkout, signature verification, cancellation and signed webhook handling are implemented, but paid checkout remains disabled until `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, `RAZORPAY_WEBHOOK_SECRET`, `RAZORPAY_PLAN_ID_STARTER`, `RAZORPAY_PLAN_ID_PRO`, and `RAZORPAY_PLAN_ID_PREMIUM` are configured on the API service. Create the monthly plans in Razorpay test mode first; test webhook signatures and subscription activation before enabling live keys. Do not enter bank credentials or highly sensitive personal/medical information.
