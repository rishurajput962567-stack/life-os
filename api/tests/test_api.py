import os
import uuid
import sys
from pathlib import Path

# Make the API module importable regardless of pytest's chosen import root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Keep the test database isolated from any developer or production database.
os.environ["DATABASE_URL"] = "sqlite:///./life_os_test.sqlite"
# Existing lifecycle tests intentionally disable auth throttling; a dedicated
# test below enables it and verifies the real middleware dependency behavior.
os.environ["LIFE_OS_RATE_LIMIT_ENABLED"] = "false"

from fastapi.testclient import TestClient
from main import app, Base, engine

# Tests own their isolated SQLite schema; production schema changes use Alembic.
Base.metadata.create_all(bind=engine)
client = TestClient(app)


def new_account():
    email = f"qa-{uuid.uuid4().hex}@example.com"
    response = client.post("/auth/register", json={
        "name": "LIFE OS QA",
        "email": email,
        "password": "TestPassword!234"
    })
    assert response.status_code == 201, response.text
    login = client.post("/auth/login", json={
        "email": email,
        "password": "TestPassword!234"
    })
    assert login.status_code == 200, login.text
    return email, {"Authorization": f"Bearer {login.json()['access_token']}"}




def test_life_module_record_crud_validation_and_user_isolation():
    _, owner_headers = new_account()
    _, other_headers = new_account()

    unauthenticated = client.get("/modules")
    assert unauthenticated.status_code == 401

    created = client.post("/modules", headers=owner_headers, json={
        "module_key": "competitions",
        "title": "Apply to hackathon",
        "description": "Prepare demo and submit application",
        "status": "in_progress",
        "due_date": "2030-03-10",
        "details": {"url": "https://example.com", "priority": "high"},
    })
    assert created.status_code == 201, created.text
    record_id = created.json()["id"]
    assert created.json()["details"]["priority"] == "high"

    assert client.get("/modules", headers=owner_headers).json()[0]["id"] == record_id
    assert client.get("/modules", headers=owner_headers, params={"module_key": "competitions"}).json()[0]["title"] == "Apply to hackathon"
    assert client.get("/modules", headers=other_headers).json() == []
    assert client.patch(f"/modules/{record_id}", headers=other_headers, json={"title": "Hijack"}).status_code == 404
    assert client.delete(f"/modules/{record_id}", headers=other_headers).status_code == 404

    updated = client.patch(f"/modules/{record_id}", headers=owner_headers, json={
        "title": "Submit hackathon application", "status": "completed"
    })
    assert updated.status_code == 200, updated.text
    assert updated.json()["title"] == "Submit hackathon application"
    assert updated.json()["status"] == "completed"

    assert client.post("/modules", headers=owner_headers, json={
        "module_key": "unknown", "title": "Invalid module"
    }).status_code == 422
    assert client.post("/modules", headers=owner_headers, json={
        "module_key": "journal", "title": "   "
    }).status_code == 422
    assert client.post("/modules", headers=owner_headers, json={
        "module_key": "journal", "title": "Bad date", "due_date": "2030-3-1"
    }).status_code == 422

    exported = client.get("/account/export", headers=owner_headers)
    assert exported.status_code == 200
    assert exported.json()["module_records"][0]["id"] == record_id
    assert client.delete(f"/modules/{record_id}", headers=owner_headers).status_code == 200
    assert client.get("/modules", headers=owner_headers).json() == []



def test_health_and_public_billing():
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["dimensions"] == ["mind", "body", "career", "finance"]
    plans = client.get("/billing/plans")
    assert plans.status_code == 200
    assert plans.json()[0]["code"] == "free"


def test_auth_and_duplicate_registration():
    email, headers = new_account()
    duplicate = client.post("/auth/register", json={
        "name": "Duplicate",
        "email": email,
        "password": "TestPassword!234"
    })
    assert duplicate.status_code == 409
    assert client.get("/me", headers=headers).json()["email"] == email


def test_goal_task_habit_journal_finance_lifecycle():
    _, headers = new_account()

    goal = client.post("/goals", headers=headers, json={
        "dimension": "career", "title": "Build portfolio", "target_date": "2030-01-01"
    })
    assert goal.status_code == 201, goal.text
    goal_id = goal.json()["id"]

    wrong_dimension = client.post("/tasks", headers=headers, json={
        "dimension": "mind", "title": "Invalid link", "goal_id": goal_id
    })
    assert wrong_dimension.status_code == 422

    task = client.post("/tasks", headers=headers, json={
        "dimension": "career", "title": "Ship first project", "goal_id": goal_id,
        "due_date": "2030-01-02", "priority": "high"
    })
    assert task.status_code == 201, task.text
    task_id = task.json()["id"]
    assert client.patch(f"/tasks/{task_id}/complete", headers=headers, params={"done": "true"}).json()["done"]
    assert client.patch(f"/tasks/{task_id}", headers=headers, json={"title": "Ship MVP"}).status_code == 200
    assert client.get("/tasks", headers=headers).json()[0]["title"] == "Ship MVP"

    habit = client.post("/habits", headers=headers, json={
        "dimension": "body", "title": "Walk", "frequency": "daily"
    })
    assert habit.status_code == 201, habit.text
    habit_id = habit.json()["id"]
    assert client.post(f"/habits/{habit_id}/checkins", headers=headers, json={
        "checkin_date": "2030-01-02", "done": True
    }).status_code == 201
    assert client.patch(f"/habits/{habit_id}", headers=headers, json={"title": "Daily walk"}).status_code == 200

    journal = client.post("/journal", headers=headers, json={
        "entry_date": "2030-01-02", "mood": "Good", "content": "Made progress today."
    })
    assert journal.status_code == 201, journal.text
    assert client.patch(f"/journal/{journal.json()['id']}", headers=headers, json={
        "content": "Updated reflection."
    }).status_code == 200

    transaction = client.post("/finance/transactions", headers=headers, json={
        "kind": "income", "amount": 1000, "category": "Freelance",
        "note": "Test", "transaction_date": "2030-01-02"
    })
    assert transaction.status_code == 201, transaction.text
    assert client.patch(f"/finance/transactions/{transaction.json()['id']}", headers=headers, json={
        "amount": 1200
    }).status_code == 200

    assert client.get("/dashboard", headers=headers).status_code == 200
    assert client.get("/weekly-review", headers=headers).status_code == 200
    exported = client.get("/account/export", headers=headers)
    assert exported.status_code == 200
    export_data = exported.json()
    assert len(export_data["goals"]) == 1
    assert len(export_data["tasks"]) == 1
    assert export_data["profile"]["email"] == _
    assert export_data["journal_entries"][0]["content"] == "Updated reflection."
    assert export_data["transactions"][0]["amount"] == 1200
    assert export_data["habit_checkins"][0]["done"] is True
    # Exports must contain user data, never credentials or reusable session tokens.
    assert "password" not in export_data
    assert "password_hash" not in export_data
    assert "access_token" not in export_data
    assert "session_tokens" not in export_data

    workout = client.post("/body/workouts", headers=headers, json={
        "workout_date": "2030-01-02", "exercise": "Deadlift", "sets": 3, "reps": 5, "weight_kg": 60
    })
    skill = client.post("/career/skills", headers=headers, json={"name": "SQL", "level": 2})
    budget = client.post("/finance/budgets", headers=headers, json={"month": "2030-01", "category": "Food", "limit_amount": 3000})
    savings = client.post("/finance/savings", headers=headers, json={"title": "Laptop", "target_amount": 50000, "saved_amount": 5000})
    assert workout.status_code == 201 and skill.status_code == 201
    assert budget.status_code == 201 and savings.status_code == 201
    exported = client.get("/account/export", headers=headers)
    assert len(exported.json()["workouts"]) == 1
    assert len(exported.json()["career_skills"]) == 1
    assert len(exported.json()["monthly_budgets"]) == 1
    assert len(exported.json()["savings_goals"]) == 1

    assert client.delete(f"/finance/transactions/{transaction.json()['id']}", headers=headers).status_code == 200
    assert client.delete(f"/journal/{journal.json()['id']}", headers=headers).status_code == 200
    assert client.delete(f"/habits/{habit_id}", headers=headers).status_code == 200
    assert client.delete(f"/tasks/{task_id}", headers=headers).status_code == 200
    assert client.delete(f"/goals/{goal_id}", headers=headers).status_code == 200


def test_strict_date_and_blank_planner_validation():
    _, headers = new_account()
    invalid = client.post("/goals", headers=headers, json={
        "dimension": "mind", "title": "Bad date", "target_date": "2030-1-2"
    })
    assert invalid.status_code == 422
    blank = client.post("/planner/plan", headers=headers, json={
        "dimension": "mind", "goal": "   ", "horizon_days": 30
    })
    assert blank.status_code == 422


def test_private_routes_require_authentication():
    assert client.get("/dashboard").status_code == 401
    assert client.get("/account/export").status_code == 401
    assert client.delete("/account").status_code == 401




def test_account_deletion_removes_user_data_and_invalidates_session():
    email, headers = new_account()

    goal = client.post("/goals", headers=headers, json={
        "dimension": "mind", "title": "Delete with account"
    })
    assert goal.status_code == 201, goal.text
    task = client.post("/tasks", headers=headers, json={
        "dimension": "mind", "title": "Delete child task"
    })
    assert task.status_code == 201, task.text
    habit = client.post("/habits", headers=headers, json={
        "dimension": "body", "title": "Delete child habit"
    })
    assert habit.status_code == 201, habit.text
    habit_id = habit.json()["id"]
    checkin = client.post(f"/habits/{habit_id}/checkins", headers=headers, json={
        "checkin_date": "2030-01-02", "done": True
    })
    assert checkin.status_code == 201, checkin.text

    journal = client.post("/journal", headers=headers, json={
        "entry_date": "2030-01-02", "mood": "Good", "content": "Delete this private entry"
    })
    assert journal.status_code == 201, journal.text
    transaction = client.post("/finance/transactions", headers=headers, json={
        "kind": "expense", "amount": 250, "category": "QA", "note": "Delete this transaction",
        "transaction_date": "2030-01-02"
    })
    assert transaction.status_code == 201, transaction.text
    assert client.post("/body/workouts", headers=headers, json={
        "workout_date": "2030-01-02", "exercise": "Squat", "sets": 3
    }).status_code == 201
    assert client.post("/career/skills", headers=headers, json={"name": "Python"}).status_code == 201
    assert client.post("/finance/budgets", headers=headers, json={
        "month": "2030-01", "category": "Food", "limit_amount": 3000
    }).status_code == 201
    assert client.post("/finance/savings", headers=headers, json={
        "title": "Emergency fund", "target_amount": 10000
    }).status_code == 201

    assert client.post("/modules", headers=headers, json={"module_key":"wins","title":"Module data to delete"}).status_code == 201

    deleted = client.delete("/account", headers=headers)
    assert deleted.status_code == 200, deleted.text
    assert deleted.json() == {"deleted": True}
    assert client.get("/me", headers=headers).status_code == 401

    # Registration with the same email must now be possible, proving the user row
    # and its unique email constraint were removed with the associated data.
    recreated = client.post("/auth/register", json={
        "name": "Recreated QA", "email": email, "password": "TestPassword!234"
    })
    assert recreated.status_code == 201, recreated.text


def test_user_data_isolation_and_logout():
    _, owner_headers = new_account()
    _, other_headers = new_account()

    goal = client.post("/goals", headers=owner_headers, json={
        "dimension": "mind", "title": "Private goal"
    })
    assert goal.status_code == 201, goal.text
    goal_id = goal.json()["id"]

    assert client.get("/goals", headers=owner_headers).json()[0]["title"] == "Private goal"
    assert client.get("/goals", headers=other_headers).json() == []
    assert client.patch(f"/goals/{goal_id}", headers=other_headers, json={
        "title": "Unauthorized edit"
    }).status_code == 404
    assert client.delete(f"/goals/{goal_id}", headers=other_headers).status_code == 404

    token = owner_headers["Authorization"].split(" ", 1)[1]
    assert client.post("/auth/logout", headers=owner_headers).status_code == 200
    assert client.get("/me", headers=owner_headers).status_code == 401
    assert token


def test_invalid_values_are_rejected_across_dimensions():
    _, headers = new_account()

    assert client.post("/goals", headers=headers, json={
        "dimension": "other", "title": "Invalid dimension"
    }).status_code == 422

    assert client.post("/habits", headers=headers, json={
        "dimension": "body", "title": "Sleep", "frequency": "monthly"
    }).status_code == 422

    assert client.post("/journal", headers=headers, json={
        "entry_date": "2030-01-01", "mood": "Amazing", "content": "Test"
    }).status_code == 422

    assert client.post("/finance/transactions", headers=headers, json={
        "kind": "transfer", "amount": 100, "category": "Test",
        "transaction_date": "2030-01-01"
    }).status_code == 422

    assert client.post("/finance/transactions", headers=headers, json={
        "kind": "expense", "amount": -10, "category": "Test",
        "transaction_date": "2030-01-01"
    }).status_code == 422


def test_planner_creates_dimension_consistent_goal_and_actions():
    _, headers = new_account()
    response = client.post("/planner/plan", headers=headers, json={
        "dimension": "career", "goal": "Become a better Python developer", "horizon_days": 30
    })
    assert response.status_code == 201, response.text
    result = response.json()
    assert result["goal"]["dimension"] == "career"
    assert len(result["tasks"]) == 5
    tasks = client.get("/tasks", headers=headers, params={"dimension": "career"}).json()
    assert len(tasks) == 5
    assert all(task["goal_id"] == result["goal"]["id"] for task in tasks)


def test_billing_checkout_disabled_and_signature_verification(monkeypatch):
    import hashlib
    import hmac
    import json
    from main import BillingSubscription, SessionLocal

    _, headers = new_account()
    monkeypatch.delenv("LIFE_OS_BILLING_ENABLED", raising=False)
    monkeypatch.delenv("RAZORPAY_KEY_ID", raising=False)
    disabled = client.post("/billing/checkout", headers=headers, json={"plan_code": "starter"})
    assert disabled.status_code == 503
    assert "beta remains free" in disabled.json()["detail"]

    # Seed a pending subscription in the isolated test database.
    with SessionLocal() as db:
        user = db.scalar(__import__("sqlalchemy").select(__import__("main").User).where(
            __import__("main").User.email == client.get("/me", headers=headers).json()["email"]
        ))
        subscription_id = "sub_test_" + uuid.uuid4().hex[:16]
        db.add(BillingSubscription(user_id=user.id, razorpay_subscription_id=subscription_id,
                                   plan_code="starter", status="created"))
        db.commit()

    secret = "unit-test-key-secret"
    monkeypatch.setenv("RAZORPAY_KEY_SECRET", secret)
    payment_id = "pay_test_" + uuid.uuid4().hex[:16]
    message = f"{payment_id}|{subscription_id}".encode()
    signature = hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()
    verified = client.post("/billing/verify", headers=headers, json={
        "subscription_id": subscription_id,
        "razorpay_payment_id": payment_id,
        "razorpay_signature": signature,
    })
    assert verified.status_code == 200, verified.text
    assert verified.json()["verified"] is True
    assert verified.json()["status"] == "authenticated"

    bad = client.post("/billing/verify", headers=headers, json={
        "subscription_id": subscription_id,
        "razorpay_payment_id": payment_id,
        "razorpay_signature": "0" * 64,
    })
    assert bad.status_code == 400


def test_billing_webhook_signature_and_idempotency(monkeypatch):
    import hashlib
    import hmac
    import json

    from main import BillingSubscription, BillingWebhookEvent, SessionLocal, User
    _, headers = new_account()
    email = client.get("/me", headers=headers).json()["email"]
    with SessionLocal() as db:
        user = db.scalar(__import__("sqlalchemy").select(User).where(User.email == email))
        subscription_id = "sub_hook_" + uuid.uuid4().hex[:16]
        db.add(BillingSubscription(user_id=user.id, razorpay_subscription_id=subscription_id,
                                   plan_code="pro", status="created"))
        db.commit()

    secret = "unit-test-webhook-secret"
    monkeypatch.setenv("RAZORPAY_WEBHOOK_SECRET", secret)
    payload = {
        "event": "subscription.activated",
        "payload": {"subscription": {"entity": {"id": subscription_id, "status": "active"}}},
    }
    raw = json.dumps(payload, separators=(",", ":")).encode()
    signature = hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    event_id = "evt_" + uuid.uuid4().hex
    invalid = client.post("/billing/webhook", content=raw, headers={
        "x-razorpay-signature": "0" * 64, "x-razorpay-event-id": event_id,
        "content-type": "application/json",
    })
    assert invalid.status_code == 401

    accepted = client.post("/billing/webhook", content=raw, headers={
        "x-razorpay-signature": signature, "x-razorpay-event-id": event_id,
        "content-type": "application/json",
    })
    assert accepted.status_code == 200, accepted.text
    duplicate = client.post("/billing/webhook", content=raw, headers={
        "x-razorpay-signature": signature, "x-razorpay-event-id": event_id,
        "content-type": "application/json",
    })
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    with SessionLocal() as db:
        stored = db.scalar(__import__("sqlalchemy").select(BillingSubscription).where(
            BillingSubscription.razorpay_subscription_id == subscription_id
        ))
        assert stored.status == "active"
        assert db.scalar(__import__("sqlalchemy").select(BillingWebhookEvent).where(
            BillingWebhookEvent.event_id == event_id
        )) is not None


def test_private_data_isolation_for_every_dimension_resource():
    _, owner_headers = new_account()
    _, other_headers = new_account()

    goal = client.post("/goals", headers=owner_headers, json={
        "dimension": "career", "title": "Owner-only goal"
    }).json()
    task = client.post("/tasks", headers=owner_headers, json={
        "dimension": "career", "title": "Owner-only task", "goal_id": goal["id"]
    }).json()
    habit = client.post("/habits", headers=owner_headers, json={
        "dimension": "body", "title": "Owner-only habit"
    }).json()
    checkin = client.post(f"/habits/{habit['id']}/checkins", headers=owner_headers, json={
        "checkin_date": "2030-02-01", "done": True
    })
    assert checkin.status_code == 201

    journal = client.post("/journal", headers=owner_headers, json={
        "entry_date": "2030-02-01", "mood": "Good", "content": "Private reflection"
    }).json()
    transaction = client.post("/finance/transactions", headers=owner_headers, json={
        "kind": "expense", "amount": 50, "category": "Private",
        "transaction_date": "2030-02-01"
    }).json()

    assert client.get("/goals", headers=other_headers).json() == []
    assert client.get("/tasks", headers=other_headers).json() == []
    assert client.get("/habits", headers=other_headers).json() == []
    assert client.get("/journal", headers=other_headers).json() == []
    assert client.get("/finance/transactions", headers=other_headers).json() == []

    # The account export endpoint must apply the same per-user isolation as
    # the individual list endpoints; another account must receive no records.
    other_export_response = client.get("/account/export", headers=other_headers)
    assert other_export_response.status_code == 200, other_export_response.text
    other_export = other_export_response.json()
    assert other_export["goals"] == []
    assert other_export["tasks"] == []
    assert other_export["habits"] == []
    assert other_export["habit_checkins"] == []
    assert other_export["journal_entries"] == []
    assert other_export["transactions"] == []

    assert client.patch(f"/tasks/{task['id']}", headers=other_headers, json={
        "title": "Unauthorized"
    }).status_code == 404
    assert client.delete(f"/tasks/{task['id']}", headers=other_headers).status_code == 404
    assert client.get(f"/habits/{habit['id']}/checkins", headers=other_headers).status_code == 404
    assert client.post(f"/habits/{habit['id']}/checkins", headers=other_headers, json={
        "checkin_date": "2030-02-02", "done": True
    }).status_code == 404
    assert client.patch(f"/journal/{journal['id']}", headers=other_headers, json={
        "content": "Unauthorized"
    }).status_code == 404
    assert client.delete(f"/journal/{journal['id']}", headers=other_headers).status_code == 404
    assert client.patch(f"/finance/transactions/{transaction['id']}", headers=other_headers, json={
        "amount": 999
    }).status_code == 404
    assert client.delete(f"/finance/transactions/{transaction['id']}", headers=other_headers).status_code == 404



def test_body_workout_log_lifecycle_validation_and_privacy():
    _, owner_headers = new_account()
    _, other_headers = new_account()

    created = client.post("/body/workouts", headers=owner_headers, json={
        "workout_date": "2030-04-01",
        "exercise": "Bench press",
        "sets": 3,
        "reps": 10,
        "weight_kg": 40,
        "duration_minutes": 25,
        "notes": "Controlled reps",
    })
    assert created.status_code == 201, created.text
    workout_id = created.json()["id"]
    assert client.get("/body/workouts", headers=owner_headers).json()[0]["exercise"] == "Bench press"
    assert client.get("/body/workouts", headers=other_headers).json() == []

    updated = client.patch(f"/body/workouts/{workout_id}", headers=owner_headers, json={
        "exercise": "Incline bench press", "weight_kg": 35
    })
    assert updated.status_code == 200, updated.text
    assert updated.json()["exercise"] == "Incline bench press"
    assert client.patch(f"/body/workouts/{workout_id}", headers=other_headers, json={
        "exercise": "Not yours"
    }).status_code == 404
    assert client.delete(f"/body/workouts/{workout_id}", headers=other_headers).status_code == 404

    assert client.post("/body/workouts", headers=owner_headers, json={
        "workout_date": "2030-4-1", "exercise": "Bad date"
    }).status_code == 422
    assert client.post("/body/workouts", headers=owner_headers, json={
        "workout_date": "2030-04-01", "exercise": "   "
    }).status_code == 422
    assert client.post("/body/workouts", headers=owner_headers, json={
        "workout_date": "2030-04-01", "exercise": "Squat", "sets": 0
    }).status_code == 422

    assert client.delete(f"/body/workouts/{workout_id}", headers=owner_headers).status_code == 200
    assert client.get("/body/workouts", headers=owner_headers).json() == []



def test_career_skills_and_finance_budget_savings_lifecycle_privacy():
    _, owner_headers = new_account()
    _, other_headers = new_account()

    skill = client.post("/career/skills", headers=owner_headers, json={
        "name": "Python", "category": "Technical", "level": 2,
        "target_level": 5, "weekly_hours": 4
    })
    assert skill.status_code == 201, skill.text
    skill_id = skill.json()["id"]
    assert client.get("/career/skills", headers=owner_headers).json()[0]["name"] == "Python"
    assert client.get("/career/skills", headers=other_headers).json() == []
    updated_skill = client.patch(f"/career/skills/{skill_id}", headers=owner_headers, json={"level": 3})
    assert updated_skill.status_code == 200 and updated_skill.json()["level"] == 3
    assert client.patch(f"/career/skills/{skill_id}", headers=other_headers, json={"level": 5}).status_code == 404

    budget = client.post("/finance/budgets", headers=owner_headers, json={
        "month": "2030-05", "category": "Food", "limit_amount": 5000
    })
    assert budget.status_code == 201, budget.text
    budget_id = budget.json()["id"]
    # Saving the same month/category updates the existing budget, not duplicates it.
    repeated = client.post("/finance/budgets", headers=owner_headers, json={
        "month": "2030-05", "category": "Food", "limit_amount": 6000
    })
    assert repeated.status_code == 201 and repeated.json()["id"] == budget_id
    assert client.get("/finance/budgets", headers=owner_headers, params={"month": "2030-05"}).json()[0]["limit_amount"] == 6000
    assert client.get("/finance/budgets", headers=other_headers).json() == []

    tx = client.post("/finance/transactions", headers=owner_headers, json={
        "kind": "expense", "amount": 1250, "category": "Food", "transaction_date": "2030-05-02"
    })
    assert tx.status_code == 201
    analytics = client.get("/finance/analytics", headers=owner_headers, params={"month": "2030-05"})
    assert analytics.status_code == 200
    assert analytics.json()["categories"][0]["spent"] == 1250
    assert analytics.json()["categories"][0]["remaining"] == 4750
    assert client.get("/finance/analytics", headers=other_headers, params={"month": "2030-05"}).json()["expenses"] == 0

    savings = client.post("/finance/savings", headers=owner_headers, json={
        "title": "Emergency fund", "target_amount": 10000, "saved_amount": 1000
    })
    assert savings.status_code == 201, savings.text
    savings_id = savings.json()["id"]
    assert client.patch(f"/finance/savings/{savings_id}", headers=owner_headers, json={
        "saved_amount": 2500
    }).json()["saved_amount"] == 2500
    assert client.get("/finance/savings", headers=other_headers).json() == []
    assert client.patch(f"/finance/savings/{savings_id}", headers=other_headers, json={
        "saved_amount": 9000
    }).status_code == 404
    assert client.delete(f"/finance/budgets/{budget_id}", headers=other_headers).status_code == 404

    assert client.delete(f"/career/skills/{skill_id}", headers=owner_headers).status_code == 200
    assert client.delete(f"/finance/budgets/{budget_id}", headers=owner_headers).status_code == 200
    assert client.delete(f"/finance/savings/{savings_id}", headers=owner_headers).status_code == 200


def test_saved_data_survives_a_fresh_login_session():
    email, headers = new_account()

    goal_response = client.post("/goals", headers=headers, json={
        "dimension": "career", "title": "Persistent career goal"
    })
    assert goal_response.status_code == 201, goal_response.text
    goal_id = goal_response.json()["id"]

    task_response = client.post("/tasks", headers=headers, json={
        "dimension": "career", "title": "Persistent task", "goal_id": goal_id
    })
    assert task_response.status_code == 201, task_response.text

    habit_response = client.post("/habits", headers=headers, json={
        "dimension": "body", "title": "Persistent workout habit", "frequency": "daily"
    })
    assert habit_response.status_code == 201, habit_response.text

    journal_response = client.post("/journal", headers=headers, json={
        "entry_date": "2030-03-01", "mood": "Good", "content": "Saved before re-login"
    })
    assert journal_response.status_code == 201, journal_response.text

    finance_response = client.post("/finance/transactions", headers=headers, json={
        "kind": "income", "amount": 1250, "category": "Freelance",
        "transaction_date": "2030-03-01"
    })
    assert finance_response.status_code == 201, finance_response.text

    relogin = client.post("/auth/login", json={
        "email": email, "password": "TestPassword!234"
    })
    assert relogin.status_code == 200, relogin.text
    fresh_headers = {"Authorization": f"Bearer {relogin.json()['access_token']}"}

    assert client.get("/goals", headers=fresh_headers).json()[0]["title"] == "Persistent career goal"
    assert client.get("/tasks", headers=fresh_headers).json()[0]["title"] == "Persistent task"
    assert client.get("/habits", headers=fresh_headers).json()[0]["title"] == "Persistent workout habit"
    assert client.get("/journal", headers=fresh_headers).json()[0]["content"] == "Saved before re-login"
    assert client.get("/finance/transactions", headers=fresh_headers).json()[0]["amount"] == 1250
    assert client.get("/dashboard", headers=fresh_headers).status_code == 200

def test_finance_month_and_transaction_date_validation():
    _, headers = new_account()

    for month in ("2030-5", "2030-13", "2030/05", "abcd-ef"):
        response = client.post("/finance/budgets", headers=headers, json={
            "month": month, "category": "Food", "limit_amount": 1000
        })
        assert response.status_code == 422, (month, response.text)

    for month in ("2030-5", "2030-13", "2030/05", "abcd-ef"):
        response = client.get("/finance/analytics", headers=headers, params={"month": month})
        assert response.status_code == 422, (month, response.text)

    invalid_transaction = client.post("/finance/transactions", headers=headers, json={
        "kind": "expense", "amount": 100, "category": "Food",
        "transaction_date": "2030-02-30"
    })
    assert invalid_transaction.status_code == 422

    valid_transaction = client.post("/finance/transactions", headers=headers, json={
        "kind": "expense", "amount": 100, "category": "Food",
        "transaction_date": "2030-02-28"
    })
    assert valid_transaction.status_code == 201, valid_transaction.text


def test_habit_checkin_and_journal_reject_invalid_dates():
    _, headers = new_account()
    habit = client.post("/habits", headers=headers, json={
        "dimension": "body", "title": "Daily walk"
    })
    assert habit.status_code == 201, habit.text
    habit_id = habit.json()["id"]

    invalid_checkin = client.post(f"/habits/{habit_id}/checkins", headers=headers, json={
        "checkin_date": "2030-02-30", "done": True
    })
    assert invalid_checkin.status_code == 422

    invalid_journal = client.post("/journal", headers=headers, json={
        "entry_date": "2030-02-30", "mood": "Good", "content": "Invalid date"
    })
    assert invalid_journal.status_code == 422

def test_login_rejects_wrong_password_and_expired_session():
    from datetime import datetime, timedelta, timezone
    from main import SessionToken, SessionLocal, User
    from sqlalchemy import select

    email, headers = new_account()
    wrong_password = client.post("/auth/login", json={
        "email": email, "password": "DefinitelyWrongPassword!123"
    })
    assert wrong_password.status_code == 401

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        token = headers["Authorization"].split(" ", 1)[1]
        session = db.scalar(select(SessionToken).where(
            SessionToken.token_hash == __import__("main").digest(token)
        ))
        assert session is not None
        session.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        db.commit()

    expired = client.get("/me", headers=headers)
    assert expired.status_code == 401



def test_security_headers_are_present_on_api_responses():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
    assert response.headers["permissions-policy"] == "camera=(), microphone=(), geolocation=()"
    assert response.headers["strict-transport-security"] == "max-age=31536000; includeSubDomains"
    assert response.headers["x-permitted-cross-domain-policies"] == "none"
    assert response.headers["cross-origin-opener-policy"] == "same-origin"
    assert response.headers["cache-control"] == "no-store"


def test_financial_and_fitness_numeric_inputs_reject_non_finite_values():
    _, headers = new_account()

    invalid_requests = [
        ("/body/workouts", {
            "workout_date": "2030-06-01", "exercise": "Squat", "weight_kg": "Infinity"
        }),
        ("/career/skills", {
            "name": "Python", "weekly_hours": "NaN"
        }),
        ("/finance/budgets", {
            "month": "2030-06", "category": "Food", "limit_amount": "Infinity"
        }),
        ("/finance/savings", {
            "title": "Emergency fund", "target_amount": "Infinity"
        }),
        ("/finance/transactions", {
            "kind": "expense", "amount": "NaN", "category": "Food",
            "transaction_date": "2030-06-01"
        }),
    ]

    import json

    for path, payload in invalid_requests:
        # String forms let Pydantic reject these values while keeping the
        # validation response JSON-serializable.
        response = client.post(path, headers=headers, json=payload)
        assert response.status_code == 422, (path, response.text)

    transaction = client.post("/finance/transactions", headers=headers, json={
        "kind": "expense", "amount": 100, "category": "Food",
        "transaction_date": "2030-06-01"
    })
    assert transaction.status_code == 201, transaction.text
    transaction_id = transaction.json()["id"]
    invalid_update = client.patch(
        f"/finance/transactions/{transaction_id}",
        headers=headers,
        json={"amount": "Infinity"},
    )
    assert invalid_update.status_code == 422, invalid_update.text
    unchanged = client.get("/finance/transactions", headers=headers)
    assert unchanged.json()[0]["amount"] == 100



def test_login_rejects_empty_and_oversized_passwords_before_hash_verification():
    email, _ = new_account()

    empty_password = client.post("/auth/login", json={
        "email": email, "password": ""
    })
    assert empty_password.status_code == 422

    oversized_password = client.post("/auth/login", json={
        "email": email, "password": "x" * 129
    })
    assert oversized_password.status_code == 422

    valid_password = client.post("/auth/login", json={
        "email": email, "password": "TestPassword!234"
    })
    assert valid_password.status_code == 200, valid_password.text


def test_account_export_does_not_leak_other_users_body_career_or_finance_records():
    owner_email, owner_headers = new_account()
    _, other_headers = new_account()

    workout = client.post("/body/workouts", headers=owner_headers, json={
        "workout_date": "2030-07-01", "exercise": "Private workout", "sets": 3
    })
    skill = client.post("/career/skills", headers=owner_headers, json={
        "name": "Private skill", "level": 2, "weekly_hours": 4
    })
    budget = client.post("/finance/budgets", headers=owner_headers, json={
        "month": "2030-07", "category": "Private budget", "limit_amount": 2500
    })
    savings = client.post("/finance/savings", headers=owner_headers, json={
        "title": "Private savings goal", "target_amount": 10000, "saved_amount": 500
    })

    assert workout.status_code == 201, workout.text
    assert skill.status_code == 201, skill.text
    assert budget.status_code == 201, budget.text
    assert savings.status_code == 201, savings.text

    owner_export_response = client.get("/account/export", headers=owner_headers)
    assert owner_export_response.status_code == 200, owner_export_response.text
    owner_export = owner_export_response.json()
    assert owner_export["profile"]["email"] == owner_email
    assert len(owner_export["workouts"]) == 1
    assert len(owner_export["career_skills"]) == 1
    assert len(owner_export["monthly_budgets"]) == 1
    assert len(owner_export["savings_goals"]) == 1

    other_export_response = client.get("/account/export", headers=other_headers)
    assert other_export_response.status_code == 200, other_export_response.text
    other_export = other_export_response.json()
    assert other_export["workouts"] == []
    assert other_export["career_skills"] == []
    assert other_export["monthly_budgets"] == []
    assert other_export["savings_goals"] == []


def test_all_private_dimension_routes_require_authentication():
    # Public health and plan discovery are covered separately. Every personal
    # workspace and account route must reject requests without a bearer token.
    private_get_routes = [
        "/me",
        "/goals",
        "/tasks",
        "/habits",
        "/journal",
        "/dashboard",
        "/weekly-review",
        "/body/workouts",
        "/career/skills",
        "/finance/transactions",
        "/finance/budgets",
        "/finance/savings",
        "/finance/analytics?month=2030-08",
        "/billing/me",
        "/account/export",
    ]

    for path in private_get_routes:
        response = client.get(path)
        assert response.status_code == 401, (path, response.status_code, response.text)


def test_cors_allows_only_configured_frontend_origins():
    allowed = client.options(
        "/auth/login",
        headers={
            "Origin": "https://life-os-production-fa7393c1.up.railway.app",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert allowed.status_code == 200, allowed.text
    assert allowed.headers["access-control-allow-origin"] == "https://life-os-production-fa7393c1.up.railway.app"

    untrusted = client.options(
        "/auth/login",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert untrusted.status_code == 400
    assert "access-control-allow-origin" not in untrusted.headers


def test_every_supported_life_os_module_accepts_full_crud():
    """Exercise create/list/update/delete for all 25 workspace module keys."""
    _, headers = new_account()
    module_keys = [
        "competitions", "opportunities", "projects", "applications", "learning",
        "skills", "goals", "habits", "exercise", "nutrition", "books", "hobbies",
        "focus", "people", "call_log", "events", "content", "socials", "ai_coach",
        "journal", "gratitude", "medical", "weekly_review", "wins", "profile",
    ]

    for module_key in module_keys:
        created = client.post("/modules", headers=headers, json={
            "module_key": module_key,
            "title": f"QA record: {module_key}",
            "description": "Automated CRUD regression test",
            "details": {"qa": True, "module": module_key},
        })
        assert created.status_code == 201, f"{module_key}: {created.text}"
        record_id = created.json()["id"]

        listed = client.get("/modules", headers=headers, params={"module_key": module_key})
        assert listed.status_code == 200, f"{module_key}: {listed.text}"
        assert any(item["id"] == record_id for item in listed.json()), module_key

        updated = client.patch(f"/modules/{record_id}", headers=headers, json={
            "title": f"Updated QA record: {module_key}",
            "status": "completed",
            "details": {"qa": True, "updated": True},
        })
        assert updated.status_code == 200, f"{module_key}: {updated.text}"
        assert updated.json()["title"] == f"Updated QA record: {module_key}"
        assert updated.json()["details"]["updated"] is True

        deleted = client.delete(f"/modules/{record_id}", headers=headers)
        assert deleted.status_code == 200, f"{module_key}: {deleted.text}"
        assert deleted.json() == {"deleted": True}


def test_logout_revokes_session_and_protected_routes_reject_token():
    _, headers = new_account()

    me_before_logout = client.get("/me", headers=headers)
    assert me_before_logout.status_code == 200

    logout = client.post("/auth/logout", headers=headers)
    assert logout.status_code == 200
    assert logout.json()["message"] == "Logged out"

    me_after_logout = client.get("/me", headers=headers)
    assert me_after_logout.status_code == 401

    modules_after_logout = client.get("/modules", headers=headers)
    assert modules_after_logout.status_code == 401


def test_registration_normalizes_email_and_rejects_blank_name():
    email = f"  QA-{uuid.uuid4().hex}@example.com  "
    response = client.post("/auth/register", json={
        "name": "  LIFE OS User  ",
        "email": email,
        "password": "TestPassword!234",
    })
    assert response.status_code == 201, response.text
    assert response.json()["email"] == email.strip().lower()
    assert response.json()["name"] == "LIFE OS User"

    blank_name = client.post("/auth/register", json={
        "name": "   ",
        "email": f"blank-{uuid.uuid4().hex}@example.com",
        "password": "TestPassword!234",
    })
    assert blank_name.status_code == 422


def test_auth_rate_limit_returns_429_and_retry_after(monkeypatch):
    monkeypatch.setenv("LIFE_OS_RATE_LIMIT_ENABLED", "true")
    limited_client = TestClient(app, client=("192.0.2.44", 12345))
    responses = [
        limited_client.post("/auth/login", json={
            "email": "missing-user@example.com",
            "password": "WrongPassword!234",
        })
        for _ in range(9)
    ]
    assert all(response.status_code == 401 for response in responses[:8])
    assert responses[8].status_code == 429
    assert int(responses[8].headers["retry-after"]) > 0
    monkeypatch.setenv("LIFE_OS_RATE_LIMIT_ENABLED", "false")
