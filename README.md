# LIFE OS

A local-first personal planning MVP that turns goals into starter tasks and supports daily task tracking and weekly reflection.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Current scope
- Goal creation with category and target date
- Rule-based starter task suggestions
- Daily task list with completion toggle
- Weekly task stats and reflection
- SQLite local database (life_os.db)

## Important limitations
This is an early prototype, not a production SaaS. It has no user accounts, cloud database, per-user data isolation, backups, or production security. The planner is deterministic and does not call an AI model/API. Avoid entering sensitive personal information. Before public launch, add authentication, authorization, secure hosting, backups, data export/deletion, and security tests.
