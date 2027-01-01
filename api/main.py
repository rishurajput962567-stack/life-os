"""LIFE OS API: authenticated, per-user life management backend."""
import hashlib
import hmac
import json
import os
import secrets
import requests
from datetime import date, datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pwdlib import PasswordHash
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, case, create_engine, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, Session
from sqlalchemy.exc import IntegrityError

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./life_os.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://") and "+psycopg" not in DATABASE_URL:
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
password_hash = PasswordHash.recommended()
# A dummy Argon2 hash keeps unknown-email and wrong-password login paths comparable.
DUMMY_PASSWORD_HASH = password_hash.hash(secrets.token_urlsafe(32))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(100))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class SessionToken(Base):
    __tablename__ = "sessions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

class Goal(Base):
    __tablename__ = "goals"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    dimension: Mapped[str] = mapped_column(String(20), index=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    target_date: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    goal_id: Mapped[Optional[int]] = mapped_column(ForeignKey("goals.id", ondelete="SET NULL"), nullable=True)
    dimension: Mapped[str] = mapped_column(String(20), index=True)
    title: Mapped[str] = mapped_column(String(200))
    due_date: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    priority: Mapped[str] = mapped_column(String(10), default="medium")
    done: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class Habit(Base):
    __tablename__ = "habits"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    dimension: Mapped[str] = mapped_column(String(20), index=True)
    title: Mapped[str] = mapped_column(String(160))
    frequency: Mapped[str] = mapped_column(String(20), default="daily")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class HabitCheckin(Base):
    __tablename__ = "habit_checkins"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    habit_id: Mapped[int] = mapped_column(ForeignKey("habits.id", ondelete="CASCADE"), index=True)
    checkin_date: Mapped[str] = mapped_column(String(10))
    done: Mapped[bool] = mapped_column(Boolean, default=True)

class WorkoutLog(Base):
    __tablename__ = "workout_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    workout_date: Mapped[str] = mapped_column(String(10), index=True)
    exercise: Mapped[str] = mapped_column(String(120))
    sets: Mapped[Optional[int]] = mapped_column(nullable=True)
    reps: Mapped[Optional[int]] = mapped_column(nullable=True)
    weight_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    duration_minutes: Mapped[Optional[int]] = mapped_column(nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

class CareerSkill(Base):
    __tablename__ = "career_skills"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(80), default="General")
    level: Mapped[int] = mapped_column(default=1)
    target_level: Mapped[int] = mapped_column(default=5)
    weekly_hours: Mapped[float] = mapped_column(Float, default=0)
    notes: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

class MonthlyBudget(Base):
    __tablename__ = "monthly_budgets"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    month: Mapped[str] = mapped_column(String(7), index=True)
    category: Mapped[str] = mapped_column(String(80))
    limit_amount: Mapped[float] = mapped_column(Float)

class SavingsGoal(Base):
    __tablename__ = "savings_goals"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(120))
    target_amount: Mapped[float] = mapped_column(Float)
    saved_amount: Mapped[float] = mapped_column(Float, default=0)
    target_date: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

class JournalEntry(Base):
    __tablename__ = "journal_entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    entry_date: Mapped[str] = mapped_column(String(10))
    mood: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    kind: Mapped[str] = mapped_column(String(10))  # income or expense
    amount: Mapped[float] = mapped_column(Float)
    category: Mapped[str] = mapped_column(String(80))
    note: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    transaction_date: Mapped[str] = mapped_column(String(10))


class ModuleRecord(Base):
    __tablename__ = "module_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    module_key: Mapped[str] = mapped_column(String(40), index=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="active")
    due_date: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    details_json: Mapped[str] = mapped_column(Text, default="{}")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class BillingSubscription(Base):
    __tablename__ = "billing_subscriptions"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    razorpay_subscription_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    plan_code: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(30), default="created", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class BillingWebhookEvent(Base):
    __tablename__ = "billing_webhook_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    event_type: Mapped[str] = mapped_column(String(80))
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class RateLimitBucket(Base):
    """Shared database-backed auth rate-limit counters for multi-replica deployments."""
    __tablename__ = "rate_limit_buckets"
    bucket_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    window_started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    request_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


app = FastAPI(title="LIFE OS API", version="0.2.0", description="Personal operating system across Mind, Body, Career and Finance.")
# The frontend calls the API from its embedded checkout frame. Keep browser origins
# explicit; bearer-token auth does not require cookie credentials.
default_origins = [
    "https://life-os-production-fa7393c1.up.railway.app",
    "http://localhost:8501",
    "http://127.0.0.1:8501",
]
origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", ",".join(default_origins)).split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
    max_age=600,
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    response.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    response.headers.setdefault("Cache-Control", "no-store")
    return response

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def enforce_auth_rate_limit(request: Request, db: Session = Depends(get_db)):
    """Apply atomic, shared auth limits without trusting forwarded client-IP headers."""
    if os.getenv("LIFE_OS_RATE_LIMIT_ENABLED", "true").lower() in {"0", "false", "no"}:
        return
    policies = {
        "/auth/login": (8, 15 * 60),
        "/auth/register": (5, 60 * 60),
    }
    policy = policies.get(request.url.path)
    if not policy:
        return
    limit, window_seconds = policy
    client_host = request.client.host if request.client else "unknown"
    bucket_key = digest(f"{request.url.path}:{client_host}")
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=window_seconds)

    # Use database-native UPSERT so all Railway replicas share one atomic counter.
    if engine.dialect.name == "sqlite":
        from sqlalchemy.dialects.sqlite import insert as dialect_insert
    elif engine.dialect.name == "postgresql":
        from sqlalchemy.dialects.postgresql import insert as dialect_insert
    else:
        raise HTTPException(503, "Authentication rate limiting is unavailable")

    reset_window = RateLimitBucket.window_started_at <= cutoff
    statement = dialect_insert(RateLimitBucket).values(
        bucket_key=bucket_key, window_started_at=now, request_count=1
    ).on_conflict_do_update(
        index_elements=[RateLimitBucket.bucket_key],
        set_={
            "window_started_at": case((reset_window, now), else_=RateLimitBucket.window_started_at),
            "request_count": case((reset_window, 1), else_=RateLimitBucket.request_count + 1),
        },
    ).returning(RateLimitBucket.request_count, RateLimitBucket.window_started_at)
    try:
        count, window_started_at = db.execute(statement).one()
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(503, "Authentication rate limiting is temporarily unavailable")
    if count > limit:
        if window_started_at.tzinfo is None:
            window_started_at = window_started_at.replace(tzinfo=timezone.utc)
        retry_after = max(1, int(window_seconds - (now - window_started_at).total_seconds()))
        raise HTTPException(
            status_code=429,
            detail="Too many authentication attempts. Please try again later.",
            headers={"Retry-After": str(retry_after)},
        )

def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    session = db.scalar(select(SessionToken).where(SessionToken.token_hash == digest(token)))
    expires_at = session.expires_at if session else None
    if expires_at and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not session or expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired or invalid", headers={"WWW-Authenticate": "Bearer"})
    user = db.get(User, session.user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

MODULE_KEYS = {"competitions","opportunities","projects","applications","learning","skills","goals","habits","exercise","nutrition","books","hobbies","focus","people","call_log","events","content","socials","ai_coach","journal","gratitude","medical","weekly_review","wins","profile"}

class ModuleRecordIn(BaseModel):
    module_key: str = Field(min_length=2, max_length=40)
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: str = Field(default="active", max_length=30)
    due_date: Optional[str] = None
    details: dict = Field(default_factory=dict)

class ModuleRecordUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: Optional[str] = Field(default=None, max_length=30)
    due_date: Optional[str] = None
    details: Optional[dict] = None

class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    # Bound password size before Argon2 verification to limit abusive CPU/memory work.
    password: str = Field(min_length=1, max_length=128)

class GoalIn(BaseModel):
    dimension: str
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    target_date: Optional[str] = None

class TaskIn(BaseModel):
    dimension: str
    title: str = Field(min_length=1, max_length=200)
    goal_id: Optional[int] = None
    due_date: Optional[str] = None
    priority: str = "medium"
    done: bool = False

class HabitIn(BaseModel):
    dimension: str
    title: str = Field(min_length=1, max_length=160)
    frequency: str = "daily"

class CheckinIn(BaseModel):
    checkin_date: str
    done: bool = True

class WorkoutIn(BaseModel):
    workout_date: str
    exercise: str = Field(min_length=1, max_length=120)
    sets: Optional[int] = Field(default=None, ge=1, le=100)
    reps: Optional[int] = Field(default=None, ge=1, le=1000)
    weight_kg: Optional[float] = Field(default=None, ge=0, le=2000, allow_inf_nan=False)
    duration_minutes: Optional[int] = Field(default=None, ge=1, le=1440)
    notes: Optional[str] = Field(default=None, max_length=500)

class WorkoutUpdate(BaseModel):
    workout_date: Optional[str] = None
    exercise: Optional[str] = Field(default=None, min_length=1, max_length=120)
    sets: Optional[int] = Field(default=None, ge=1, le=100)
    reps: Optional[int] = Field(default=None, ge=1, le=1000)
    weight_kg: Optional[float] = Field(default=None, ge=0, le=2000, allow_inf_nan=False)
    duration_minutes: Optional[int] = Field(default=None, ge=1, le=1440)
    notes: Optional[str] = Field(default=None, max_length=500)

class SkillIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(default="General", max_length=80)
    level: int = Field(default=1, ge=1, le=5)
    target_level: int = Field(default=5, ge=1, le=5)
    weekly_hours: float = Field(default=0, ge=0, le=168, allow_inf_nan=False)
    notes: Optional[str] = Field(default=None, max_length=500)

class SkillUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    category: Optional[str] = Field(default=None, max_length=80)
    level: Optional[int] = Field(default=None, ge=1, le=5)
    target_level: Optional[int] = Field(default=None, ge=1, le=5)
    weekly_hours: Optional[float] = Field(default=None, ge=0, le=168, allow_inf_nan=False)
    notes: Optional[str] = Field(default=None, max_length=500)

class BudgetIn(BaseModel):
    month: str
    category: str = Field(min_length=1, max_length=80)
    limit_amount: float = Field(gt=0, le=1000000000000, allow_inf_nan=False)

class SavingsIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    target_amount: float = Field(gt=0, le=1000000000000, allow_inf_nan=False)
    saved_amount: float = Field(default=0, ge=0, le=1000000000000, allow_inf_nan=False)
    target_date: Optional[str] = None

class SavingsUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    target_amount: Optional[float] = Field(default=None, gt=0, le=1000000000000, allow_inf_nan=False)
    saved_amount: Optional[float] = Field(default=None, ge=0, le=1000000000000, allow_inf_nan=False)
    target_date: Optional[str] = None

class JournalIn(BaseModel):
    entry_date: str
    mood: Optional[str] = None
    content: str = Field(min_length=1, max_length=10000)

class TransactionIn(BaseModel):
    kind: str
    amount: float = Field(gt=0, le=1000000000000, allow_inf_nan=False)
    category: str = Field(min_length=1, max_length=80)
    note: Optional[str] = Field(default=None, max_length=200)
    transaction_date: str

def validate_dimension(value: str):
    if value.lower() not in {"mind", "body", "career", "finance"}:
        raise HTTPException(422, "dimension must be mind, body, career or finance")
    return value.lower()

def validate_iso_date(value: Optional[str], field_name: str, required: bool = False):
    if value is None and not required:
        return None
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError("Date must use YYYY-MM-DD")
        return parsed.isoformat()
    except (TypeError, ValueError):
        raise HTTPException(422, f"{field_name} must be a valid date in YYYY-MM-DD format")

def clean_required(value: str, field_name: str, max_length: int):
    cleaned = value.strip()
    if not cleaned:
        raise HTTPException(422, f"{field_name} cannot be empty")
    if len(cleaned) > max_length:
        raise HTTPException(422, f"{field_name} must be at most {max_length} characters")
    return cleaned

@app.get("/health")
def health():
    with engine.connect() as connection:
        connection.execute(select(1))
    return {"status": "ok", "service": "life-os-api", "dimensions": ["mind", "body", "career", "finance"]}

@app.get("/modules")
def list_module_records(module_key: Optional[str] = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = select(ModuleRecord).where(ModuleRecord.user_id == user.id)
    if module_key:
        if module_key not in MODULE_KEYS: raise HTTPException(422, "Unknown LIFE OS module")
        query = query.where(ModuleRecord.module_key == module_key)
    items = db.scalars(query.order_by(ModuleRecord.created_at.desc(), ModuleRecord.id.desc())).all()
    return [{"id": x.id, "module_key": x.module_key, "title": x.title, "description": x.description, "status": x.status, "due_date": x.due_date, "details": json.loads(x.details_json or "{}"), "created_at": x.created_at.isoformat()} for x in items]

@app.post("/modules", status_code=201)
def create_module_record(data: ModuleRecordIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.module_key not in MODULE_KEYS: raise HTTPException(422, "Unknown LIFE OS module")
    item = ModuleRecord(user_id=user.id, module_key=data.module_key, title=clean_required(data.title, "Title", 200), description=data.description, status=clean_required(data.status, "Status", 30), due_date=validate_iso_date(data.due_date, "due_date"), details_json=json.dumps(data.details, ensure_ascii=False))
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "module_key": item.module_key, "title": item.title, "description": item.description, "status": item.status, "due_date": item.due_date, "details": data.details, "created_at": item.created_at.isoformat()}

@app.patch("/modules/{record_id}")
def update_module_record(record_id: int, data: ModuleRecordUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(ModuleRecord).where(ModuleRecord.id == record_id, ModuleRecord.user_id == user.id))
    if not item: raise HTTPException(404, "Module record not found")
    changes = data.model_dump(exclude_unset=True)
    if changes.get("title") is not None: item.title = clean_required(changes["title"], "Title", 200)
    if changes.get("status") is not None: item.status = clean_required(changes["status"], "Status", 30)
    if "description" in changes: item.description = changes["description"]
    if "due_date" in changes: item.due_date = validate_iso_date(changes["due_date"], "due_date")
    if "details" in changes: item.details_json = json.dumps(changes["details"] or {}, ensure_ascii=False)
    db.commit(); db.refresh(item)
    return {"id": item.id, "module_key": item.module_key, "title": item.title, "description": item.description, "status": item.status, "due_date": item.due_date, "details": json.loads(item.details_json or "{}")}

@app.delete("/modules/{record_id}")
def delete_module_record(record_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(ModuleRecord).where(ModuleRecord.id == record_id, ModuleRecord.user_id == user.id))
    if not item: raise HTTPException(404, "Module record not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.post("/auth/register", status_code=201, dependencies=[Depends(enforce_auth_rate_limit)])
def register(data: RegisterIn, db: Session = Depends(get_db)):
    name = clean_required(data.name, "Name", 100)
    email = data.email.lower().strip()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email already registered")
    user = User(email=email, name=name, password_hash=password_hash.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already registered")
    db.refresh(user)
    return {"id": user.id, "name": user.name, "email": user.email}

@app.post("/auth/login", dependencies=[Depends(enforce_auth_rate_limit)])
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower().strip()))
    stored_hash = user.password_hash if user else DUMMY_PASSWORD_HASH
    password_ok = password_hash.verify(data.password, stored_hash)
    if not user or not password_ok:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = secrets.token_urlsafe(48)
    db.add(SessionToken(user_id=user.id, token_hash=digest(token), expires_at=datetime.now(timezone.utc) + timedelta(days=30)))
    db.commit()
    return {"access_token": token, "token_type": "bearer", "expires_in": 2592000, "user": {"id": user.id, "name": user.name, "email": user.email}}

@app.post("/auth/logout")
def logout(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    session = db.scalar(select(SessionToken).where(SessionToken.token_hash == digest(token)))
    if session:
        db.delete(session)
        db.commit()
    return {"message": "Logged out"}

@app.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"id": user.id, "name": user.name, "email": user.email}

@app.post("/goals", status_code=201)
def create_goal(data: GoalIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = Goal(user_id=user.id, dimension=validate_dimension(data.dimension), title=clean_required(data.title, "Goal title", 200), description=data.description, target_date=validate_iso_date(data.target_date, "target_date"))
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "dimension": item.dimension, "title": item.title, "description": item.description, "target_date": item.target_date, "status": item.status}

@app.get("/goals")
def list_goals(dimension: Optional[str] = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = select(Goal).where(Goal.user_id == user.id)
    if dimension: query = query.where(Goal.dimension == validate_dimension(dimension))
    return [{"id": x.id, "dimension": x.dimension, "title": x.title, "description": x.description, "target_date": x.target_date, "status": x.status} for x in db.scalars(query.order_by(Goal.id.desc())).all()]

@app.delete("/goals/{goal_id}")
def delete_goal(goal_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Goal).where(Goal.id == goal_id, Goal.user_id == user.id))
    if not item: raise HTTPException(404, "Goal not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.post("/tasks", status_code=201)
def create_task(data: TaskIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dimension = validate_dimension(data.dimension)
    if data.goal_id:
        linked_goal = db.scalar(select(Goal).where(Goal.id == data.goal_id, Goal.user_id == user.id))
        if not linked_goal:
            raise HTTPException(404, "Goal not found")
        if linked_goal.dimension != dimension:
            raise HTTPException(422, "Task and linked goal must belong to the same life dimension")
    if data.priority not in {"low", "medium", "high"}: raise HTTPException(422, "priority must be low, medium or high")
    item = Task(user_id=user.id, dimension=dimension, title=clean_required(data.title, "Task title", 200), goal_id=data.goal_id, due_date=validate_iso_date(data.due_date, "due_date"), priority=data.priority, done=data.done)
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "dimension": item.dimension, "title": item.title, "goal_id": item.goal_id, "due_date": item.due_date, "priority": item.priority, "done": item.done}

@app.get("/tasks")
def list_tasks(dimension: Optional[str] = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = select(Task).where(Task.user_id == user.id)
    if dimension: query = query.where(Task.dimension == validate_dimension(dimension))
    return [{"id": x.id, "dimension": x.dimension, "title": x.title, "goal_id": x.goal_id, "due_date": x.due_date, "priority": x.priority, "done": x.done} for x in db.scalars(query.order_by(Task.done, Task.id.desc())).all()]

@app.patch("/tasks/{task_id}/complete")
def complete_task(task_id: int, done: bool = True, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Task).where(Task.id == task_id, Task.user_id == user.id))
    if not item: raise HTTPException(404, "Task not found")
    item.done = done; db.commit()
    return {"id": item.id, "done": item.done}

@app.post("/habits", status_code=201)
def create_habit(data: HabitIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.frequency not in {"daily", "weekly"}: raise HTTPException(422, "frequency must be daily or weekly")
    item = Habit(user_id=user.id, dimension=validate_dimension(data.dimension), title=clean_required(data.title, "Habit title", 160), frequency=data.frequency)
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "dimension": item.dimension, "title": item.title, "frequency": item.frequency}

@app.get("/habits")
def list_habits(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(Habit).where(Habit.user_id == user.id).order_by(Habit.id.desc())).all()
    return [{"id": x.id, "dimension": x.dimension, "title": x.title, "frequency": x.frequency} for x in items]

@app.post("/habits/{habit_id}/checkins", status_code=201)
def habit_checkin(habit_id: int, data: CheckinIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    checkin_date = validate_iso_date(data.checkin_date, "checkin_date", required=True)
    habit = db.scalar(select(Habit).where(Habit.id == habit_id, Habit.user_id == user.id))
    if not habit: raise HTTPException(404, "Habit not found")
    item = db.scalar(select(HabitCheckin).where(HabitCheckin.habit_id == habit_id, HabitCheckin.user_id == user.id, HabitCheckin.checkin_date == checkin_date))
    if item: item.done = data.done
    else: db.add(HabitCheckin(user_id=user.id, habit_id=habit_id, checkin_date=checkin_date, done=data.done))
    db.commit()
    return {"habit_id": habit_id, "date": checkin_date, "done": data.done}

@app.get("/journal")
def list_journal(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(JournalEntry).where(JournalEntry.user_id == user.id).order_by(JournalEntry.entry_date.desc())).all()
    return [{"id": x.id, "entry_date": x.entry_date, "mood": x.mood, "content": x.content} for x in items]

@app.post("/journal", status_code=201)
def create_journal(data: JournalIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.mood is not None and data.mood not in {"Low", "Okay", "Good", "Great"}:
        raise HTTPException(422, "mood must be Low, Okay, Good or Great")
    item = JournalEntry(user_id=user.id, entry_date=validate_iso_date(data.entry_date, "entry_date", required=True), mood=data.mood, content=clean_required(data.content, "Journal content", 10000))
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "entry_date": item.entry_date, "mood": item.mood, "content": item.content}

@app.get("/finance/transactions")
def list_transactions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(Transaction).where(Transaction.user_id == user.id).order_by(Transaction.transaction_date.desc())).all()
    return [{"id": x.id, "kind": x.kind, "amount": x.amount, "category": x.category, "note": x.note, "transaction_date": x.transaction_date} for x in items]

@app.post("/finance/transactions", status_code=201)
def create_transaction(data: TransactionIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.kind not in {"income", "expense"}: raise HTTPException(422, "kind must be income or expense")
    category = clean_required(data.category, "Category", 80)
    item = Transaction(user_id=user.id, kind=data.kind, amount=data.amount, category=category, note=data.note, transaction_date=validate_iso_date(data.transaction_date, "transaction_date", required=True))
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "kind": item.kind, "amount": item.amount, "category": item.category, "note": item.note, "transaction_date": item.transaction_date}

@app.get("/career/skills")
def list_skills(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(CareerSkill).where(CareerSkill.user_id == user.id).order_by(CareerSkill.name)).all()
    return [{"id": x.id, "name": x.name, "category": x.category, "level": x.level, "target_level": x.target_level, "weekly_hours": x.weekly_hours, "notes": x.notes} for x in items]

@app.post("/career/skills", status_code=201)
def create_skill(data: SkillIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = CareerSkill(user_id=user.id, name=clean_required(data.name, "Skill", 120), category=clean_required(data.category, "Category", 80), level=data.level, target_level=data.target_level, weekly_hours=data.weekly_hours, notes=data.notes)
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "name": item.name, "category": item.category, "level": item.level, "target_level": item.target_level, "weekly_hours": item.weekly_hours, "notes": item.notes}

@app.patch("/career/skills/{skill_id}")
def update_skill(skill_id: int, data: SkillUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(CareerSkill).where(CareerSkill.id == skill_id, CareerSkill.user_id == user.id))
    if not item: raise HTTPException(404, "Skill not found")
    changes = data.model_dump(exclude_unset=True)
    if changes.get("name") is not None: changes["name"] = clean_required(changes["name"], "Skill", 120)
    if changes.get("category") is not None: changes["category"] = clean_required(changes["category"], "Category", 80)
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "name": item.name, "category": item.category, "level": item.level, "target_level": item.target_level, "weekly_hours": item.weekly_hours, "notes": item.notes}

@app.delete("/career/skills/{skill_id}")
def delete_skill(skill_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(CareerSkill).where(CareerSkill.id == skill_id, CareerSkill.user_id == user.id))
    if not item: raise HTTPException(404, "Skill not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.get("/finance/budgets")
def list_budgets(month: Optional[str] = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = select(MonthlyBudget).where(MonthlyBudget.user_id == user.id)
    if month: query = query.where(MonthlyBudget.month == month)
    items = db.scalars(query.order_by(MonthlyBudget.month.desc(), MonthlyBudget.category)).all()
    return [{"id": x.id, "month": x.month, "category": x.category, "limit_amount": x.limit_amount} for x in items]

@app.post("/finance/budgets", status_code=201)
def create_budget(data: BudgetIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if len(data.month) != 7 or data.month[4] != "-":
        raise HTTPException(422, "month must use YYYY-MM format")
    try: date.fromisoformat(data.month + "-01")
    except ValueError: raise HTTPException(422, "month must be a valid YYYY-MM")
    category = clean_required(data.category, "Category", 80)
    item = db.scalar(select(MonthlyBudget).where(MonthlyBudget.user_id == user.id, MonthlyBudget.month == data.month, MonthlyBudget.category == category))
    if item:
        item.limit_amount = data.limit_amount
    else:
        item = MonthlyBudget(user_id=user.id, month=data.month, category=category, limit_amount=data.limit_amount)
        db.add(item)
    db.commit(); db.refresh(item)
    return {"id": item.id, "month": item.month, "category": item.category, "limit_amount": item.limit_amount}

@app.delete("/finance/budgets/{budget_id}")
def delete_budget(budget_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(MonthlyBudget).where(MonthlyBudget.id == budget_id, MonthlyBudget.user_id == user.id))
    if not item: raise HTTPException(404, "Budget not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.get("/finance/savings")
def list_savings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(SavingsGoal).where(SavingsGoal.user_id == user.id).order_by(SavingsGoal.id.desc())).all()
    return [{"id": x.id, "title": x.title, "target_amount": x.target_amount, "saved_amount": x.saved_amount, "target_date": x.target_date} for x in items]

@app.post("/finance/savings", status_code=201)
def create_savings(data: SavingsIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = SavingsGoal(user_id=user.id, title=clean_required(data.title, "Savings goal", 120), target_amount=data.target_amount, saved_amount=data.saved_amount, target_date=validate_iso_date(data.target_date, "target_date"))
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "title": item.title, "target_amount": item.target_amount, "saved_amount": item.saved_amount, "target_date": item.target_date}

@app.patch("/finance/savings/{goal_id}")
def update_savings(goal_id: int, data: SavingsUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(SavingsGoal).where(SavingsGoal.id == goal_id, SavingsGoal.user_id == user.id))
    if not item: raise HTTPException(404, "Savings goal not found")
    changes = data.model_dump(exclude_unset=True)
    if changes.get("title") is not None: changes["title"] = clean_required(changes["title"], "Savings goal", 120)
    if "target_date" in changes: changes["target_date"] = validate_iso_date(changes["target_date"], "target_date")
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "title": item.title, "target_amount": item.target_amount, "saved_amount": item.saved_amount, "target_date": item.target_date}

@app.delete("/finance/savings/{goal_id}")
def delete_savings(goal_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(SavingsGoal).where(SavingsGoal.id == goal_id, SavingsGoal.user_id == user.id))
    if not item: raise HTTPException(404, "Savings goal not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.get("/finance/analytics")
def finance_analytics(month: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if len(month) != 7 or month[4] != "-":
        raise HTTPException(422, "month must use YYYY-MM format")
    try: date.fromisoformat(month + "-01")
    except ValueError: raise HTTPException(422, "month must be a valid YYYY-MM")
    records = db.scalars(select(Transaction).where(Transaction.user_id == user.id, Transaction.transaction_date.startswith(month))).all()
    budgets = db.scalars(select(MonthlyBudget).where(MonthlyBudget.user_id == user.id, MonthlyBudget.month == month)).all()
    spent = {}
    for row in records:
        if row.kind == "expense": spent[row.category] = spent.get(row.category, 0) + row.amount
    return {"month": month, "income": sum(x.amount for x in records if x.kind == "income"), "expenses": sum(x.amount for x in records if x.kind == "expense"), "categories": [{"category": b.category, "budget": b.limit_amount, "spent": spent.get(b.category, 0), "remaining": b.limit_amount - spent.get(b.category, 0)} for b in budgets], "unbudgeted_categories": [{"category": key, "spent": value} for key, value in spent.items() if key not in {b.category for b in budgets}]}

@app.get("/dashboard")
def dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    goals = db.scalar(select(func.count()).select_from(Goal).where(Goal.user_id == user.id, Goal.status == "active")) or 0
    tasks = db.scalar(select(func.count()).select_from(Task).where(Task.user_id == user.id)) or 0
    done = db.scalar(select(func.count()).select_from(Task).where(Task.user_id == user.id, Task.done.is_(True))) or 0
    finance = {}
    for dimension in ("mind", "body", "career", "finance"):
        finance[dimension] = {
            "goals": db.scalar(select(func.count()).select_from(Goal).where(Goal.user_id == user.id, Goal.dimension == dimension)) or 0,
            "tasks": db.scalar(select(func.count()).select_from(Task).where(Task.user_id == user.id, Task.dimension == dimension)) or 0,
        }
    income = db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.user_id == user.id, Transaction.kind == "income")) or 0
    expenses = db.scalar(select(func.coalesce(func.sum(Transaction.amount), 0)).where(Transaction.user_id == user.id, Transaction.kind == "expense")) or 0
    return {"active_goals": goals, "total_tasks": tasks, "completed_tasks": done, "completion_rate": round(done / tasks * 100, 1) if tasks else 0, "dimensions": finance, "finance": {"income": income, "expenses": expenses, "balance": income - expenses}}

@app.get("/docs-info")
def docs_info():
    return {"openapi": "/docs", "note": "API docs are public; all personal data routes require a bearer token."}



class GoalUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    target_date: Optional[str] = None
    status: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    due_date: Optional[str] = None
    priority: Optional[str] = None
    done: Optional[bool] = None
    goal_id: Optional[int] = None

class HabitUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=160)
    frequency: Optional[str] = None

class JournalUpdate(BaseModel):
    entry_date: Optional[str] = None
    mood: Optional[str] = None
    content: Optional[str] = Field(default=None, min_length=1, max_length=10000)

class TransactionUpdate(BaseModel):
    kind: Optional[str] = None
    amount: Optional[float] = Field(default=None, gt=0, le=1000000000000, allow_inf_nan=False)
    category: Optional[str] = Field(default=None, min_length=1, max_length=80)
    note: Optional[str] = Field(default=None, max_length=200)
    transaction_date: Optional[str] = None

@app.patch("/goals/{goal_id}")
def update_goal(goal_id: int, data: GoalUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Goal).where(Goal.id == goal_id, Goal.user_id == user.id))
    if not item: raise HTTPException(404, "Goal not found")
    changes = data.model_dump(exclude_unset=True)
    if changes.get("title") is not None: changes["title"] = clean_required(changes["title"], "Goal title", 200)
    if "target_date" in changes: changes["target_date"] = validate_iso_date(changes["target_date"], "target_date")
    if "status" in changes and changes["status"] not in {"active", "completed", "paused"}:
        raise HTTPException(422, "status must be active, completed or paused")
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "dimension": item.dimension, "title": item.title, "description": item.description, "target_date": item.target_date, "status": item.status}

@app.patch("/tasks/{task_id}")
def update_task(task_id: int, data: TaskUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Task).where(Task.id == task_id, Task.user_id == user.id))
    if not item: raise HTTPException(404, "Task not found")
    changes = data.model_dump(exclude_unset=True)
    if "goal_id" in changes and changes["goal_id"] is not None:
        linked_goal = db.scalar(select(Goal).where(Goal.id == changes["goal_id"], Goal.user_id == user.id))
        if not linked_goal:
            raise HTTPException(404, "Goal not found")
        if linked_goal.dimension != item.dimension:
            raise HTTPException(422, "Task and linked goal must belong to the same life dimension")
    if changes.get("priority") is not None and changes["priority"] not in {"low", "medium", "high"}:
        raise HTTPException(422, "priority must be low, medium or high")
    if changes.get("title") is not None: changes["title"] = clean_required(changes["title"], "Task title", 200)
    if "due_date" in changes: changes["due_date"] = validate_iso_date(changes["due_date"], "due_date")
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "dimension": item.dimension, "title": item.title, "goal_id": item.goal_id, "due_date": item.due_date, "priority": item.priority, "done": item.done}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Task).where(Task.id == task_id, Task.user_id == user.id))
    if not item: raise HTTPException(404, "Task not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.patch("/habits/{habit_id}")
def update_habit(habit_id: int, data: HabitUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Habit).where(Habit.id == habit_id, Habit.user_id == user.id))
    if not item: raise HTTPException(404, "Habit not found")
    changes = data.model_dump(exclude_unset=True)
    if changes.get("title") is not None: changes["title"] = clean_required(changes["title"], "Habit title", 160)
    if changes.get("frequency") is not None and changes["frequency"] not in {"daily", "weekly"}: raise HTTPException(422, "frequency must be daily or weekly")
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "dimension": item.dimension, "title": item.title, "frequency": item.frequency}

@app.delete("/habits/{habit_id}")
def delete_habit(habit_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Habit).where(Habit.id == habit_id, Habit.user_id == user.id))
    if not item: raise HTTPException(404, "Habit not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.get("/habits/{habit_id}/checkins")
def list_habit_checkins(habit_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    habit = db.scalar(select(Habit).where(Habit.id == habit_id, Habit.user_id == user.id))
    if not habit: raise HTTPException(404, "Habit not found")
    items = db.scalars(select(HabitCheckin).where(HabitCheckin.habit_id == habit_id, HabitCheckin.user_id == user.id).order_by(HabitCheckin.checkin_date.desc())).all()
    return [{"date": x.checkin_date, "done": x.done} for x in items]

@app.get("/body/workouts")
def list_workouts(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.scalars(select(WorkoutLog).where(WorkoutLog.user_id == user.id).order_by(WorkoutLog.workout_date.desc(), WorkoutLog.id.desc())).all()
    return [{"id": x.id, "workout_date": x.workout_date, "exercise": x.exercise, "sets": x.sets, "reps": x.reps, "weight_kg": x.weight_kg, "duration_minutes": x.duration_minutes, "notes": x.notes} for x in items]

@app.post("/body/workouts", status_code=201)
def create_workout(data: WorkoutIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = WorkoutLog(user_id=user.id, workout_date=validate_iso_date(data.workout_date, "workout_date", required=True), exercise=clean_required(data.exercise, "Exercise", 120), sets=data.sets, reps=data.reps, weight_kg=data.weight_kg, duration_minutes=data.duration_minutes, notes=data.notes)
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "workout_date": item.workout_date, "exercise": item.exercise, "sets": item.sets, "reps": item.reps, "weight_kg": item.weight_kg, "duration_minutes": item.duration_minutes, "notes": item.notes}

@app.patch("/body/workouts/{workout_id}")
def update_workout(workout_id: int, data: WorkoutUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(WorkoutLog).where(WorkoutLog.id == workout_id, WorkoutLog.user_id == user.id))
    if not item: raise HTTPException(404, "Workout not found")
    changes = data.model_dump(exclude_unset=True)
    if "workout_date" in changes: changes["workout_date"] = validate_iso_date(changes["workout_date"], "workout_date", required=True)
    if changes.get("exercise") is not None: changes["exercise"] = clean_required(changes["exercise"], "Exercise", 120)
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "workout_date": item.workout_date, "exercise": item.exercise, "sets": item.sets, "reps": item.reps, "weight_kg": item.weight_kg, "duration_minutes": item.duration_minutes, "notes": item.notes}

@app.delete("/body/workouts/{workout_id}")
def delete_workout(workout_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(WorkoutLog).where(WorkoutLog.id == workout_id, WorkoutLog.user_id == user.id))
    if not item: raise HTTPException(404, "Workout not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.patch("/journal/{entry_id}")
def update_journal(entry_id: int, data: JournalUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(JournalEntry).where(JournalEntry.id == entry_id, JournalEntry.user_id == user.id))
    if not item: raise HTTPException(404, "Journal entry not found")
    changes = data.model_dump(exclude_unset=True)
    if "entry_date" in changes: changes["entry_date"] = validate_iso_date(changes["entry_date"], "entry_date", required=True)
    if changes.get("content") is not None: changes["content"] = clean_required(changes["content"], "Journal content", 10000)
    if changes.get("mood") is not None and changes["mood"] not in {"Low", "Okay", "Good", "Great"}: raise HTTPException(422, "mood must be Low, Okay, Good or Great")
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "entry_date": item.entry_date, "mood": item.mood, "content": item.content}

@app.delete("/journal/{entry_id}")
def delete_journal(entry_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(JournalEntry).where(JournalEntry.id == entry_id, JournalEntry.user_id == user.id))
    if not item: raise HTTPException(404, "Journal entry not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.patch("/finance/transactions/{transaction_id}")
def update_transaction(transaction_id: int, data: TransactionUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user.id))
    if not item: raise HTTPException(404, "Transaction not found")
    changes = data.model_dump(exclude_unset=True)
    if changes.get("kind") is not None and changes["kind"] not in {"income", "expense"}:
        raise HTTPException(422, "kind must be income or expense")
    if changes.get("category") is not None: changes["category"] = clean_required(changes["category"], "Category", 80)
    if "transaction_date" in changes: changes["transaction_date"] = validate_iso_date(changes["transaction_date"], "transaction_date", required=True)
    for key, value in changes.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "kind": item.kind, "amount": item.amount, "category": item.category, "note": item.note, "transaction_date": item.transaction_date}

@app.delete("/finance/transactions/{transaction_id}")
def delete_transaction(transaction_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(Transaction).where(Transaction.id == transaction_id, Transaction.user_id == user.id))
    if not item: raise HTTPException(404, "Transaction not found")
    db.delete(item); db.commit()
    return {"deleted": True}

@app.get("/weekly-review")
def weekly_review(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    since = (datetime.now(timezone.utc).date() - timedelta(days=7)).isoformat()
    created = db.scalar(select(func.count()).select_from(Task).where(Task.user_id == user.id, Task.created_at >= datetime.now(timezone.utc) - timedelta(days=7))) or 0
    completed = db.scalar(select(func.count()).select_from(Task).where(Task.user_id == user.id, Task.done.is_(True), Task.created_at >= datetime.now(timezone.utc) - timedelta(days=7))) or 0
    habit_done = db.scalar(select(func.count()).select_from(HabitCheckin).where(HabitCheckin.user_id == user.id, HabitCheckin.checkin_date >= since, HabitCheckin.done.is_(True))) or 0
    return {"period_days": 7, "tasks_created": created, "tasks_completed": completed, "completion_rate": round(completed / created * 100, 1) if created else 0, "habit_checkins": habit_done}



class PlannerIn(BaseModel):
    dimension: str
    goal: str = Field(min_length=3, max_length=200)
    horizon_days: int = Field(default=30, ge=7, le=365)

@app.post("/planner/plan", status_code=201)
def create_plan(data: PlannerIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dimension = validate_dimension(data.dimension)
    templates = {
        "mind": ["Write down your current baseline and desired outcome", "Schedule 20 minutes of focused learning", "Practice one reflection or mindfulness session", "Review what distracted you and adjust your environment", "Complete a weekly reflection and measure progress"],
        "body": ["Record your current baseline and choose a realistic target", "Plan three manageable movement sessions this week", "Set a consistent sleep and recovery routine", "Track one simple wellbeing habit each day", "Review energy, consistency and recovery at the end of the week"],
        "career": ["Define the skill or career outcome and how to measure it", "Break the outcome into three learning milestones", "Complete one focused 30-minute practice session", "Build or improve one small portfolio project", "Review progress and share one piece of work for feedback"],
        "finance": ["Write down your current monthly income and essential expenses", "Set a realistic savings target for the chosen period", "Track every expense for the next seven days", "Choose one expense to reduce or one income skill to improve", "Review your balance and adjust your budget"]
    }
    target = (datetime.now(timezone.utc).date() + timedelta(days=data.horizon_days)).isoformat()
    goal_title = clean_required(data.goal, "Goal", 200)
    goal = Goal(user_id=user.id, dimension=dimension, title=goal_title, description=f"Starter {data.horizon_days}-day plan. Review and adapt these actions to your circumstances.", target_date=target)
    db.add(goal)
    db.flush()
    tasks = []
    for index, title in enumerate(templates[dimension]):
        task = Task(user_id=user.id, goal_id=goal.id, dimension=dimension, title=title, due_date=(datetime.now(timezone.utc).date() + timedelta(days=min(index * max(1, data.horizon_days // 5), data.horizon_days))).isoformat(), priority="medium")
        db.add(task)
        tasks.append(task)
    db.commit()
    db.refresh(goal)
    return {"goal": {"id": goal.id, "dimension": goal.dimension, "title": goal.title, "target_date": goal.target_date}, "tasks": [{"id": t.id, "title": t.title, "due_date": t.due_date, "priority": t.priority, "done": t.done} for t in tasks], "note": "Template-based starter plan; not professional, medical or financial advice."}

@app.get("/today")
def today(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today_date = datetime.now(timezone.utc).date().isoformat()
    tasks = db.scalars(select(Task).where(Task.user_id == user.id, Task.due_date.is_not(None), Task.due_date <= today_date).order_by(Task.done, Task.due_date, Task.priority.desc())).all()
    habits = db.scalars(select(Habit).where(Habit.user_id == user.id)).all()
    checkins = db.scalars(select(HabitCheckin).where(HabitCheckin.user_id == user.id, HabitCheckin.checkin_date == today_date, HabitCheckin.done.is_(True))).all()
    checked = {x.habit_id for x in checkins}
    return {"date": today_date, "tasks": [{"id": t.id, "dimension": t.dimension, "title": t.title, "priority": t.priority, "due_date": t.due_date, "overdue": t.due_date < today_date and not t.done, "done": t.done} for t in tasks], "habits": [{"id": h.id, "dimension": h.dimension, "title": h.title, "checked_in": h.id in checked} for h in habits]}



@app.get("/account/export")
def export_account_data(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Export the authenticated user's LIFE OS data without exposing credentials or session tokens."""
    goals = db.scalars(select(Goal).where(Goal.user_id == user.id).order_by(Goal.id)).all()
    tasks = db.scalars(select(Task).where(Task.user_id == user.id).order_by(Task.id)).all()
    habits = db.scalars(select(Habit).where(Habit.user_id == user.id).order_by(Habit.id)).all()
    checkins = db.scalars(select(HabitCheckin).where(HabitCheckin.user_id == user.id).order_by(HabitCheckin.checkin_date)).all()
    journal = db.scalars(select(JournalEntry).where(JournalEntry.user_id == user.id).order_by(JournalEntry.entry_date)).all()
    transactions = db.scalars(select(Transaction).where(Transaction.user_id == user.id).order_by(Transaction.transaction_date)).all()
    workouts = db.scalars(select(WorkoutLog).where(WorkoutLog.user_id == user.id).order_by(WorkoutLog.workout_date)).all()
    skills = db.scalars(select(CareerSkill).where(CareerSkill.user_id == user.id).order_by(CareerSkill.id)).all()
    budgets = db.scalars(select(MonthlyBudget).where(MonthlyBudget.user_id == user.id).order_by(MonthlyBudget.month)).all()
    savings = db.scalars(select(SavingsGoal).where(SavingsGoal.user_id == user.id).order_by(SavingsGoal.id)).all()
    subscriptions = db.scalars(select(BillingSubscription).where(BillingSubscription.user_id == user.id).order_by(BillingSubscription.id)).all()
    module_records = db.scalars(select(ModuleRecord).where(ModuleRecord.user_id == user.id).order_by(ModuleRecord.id)).all()
    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "profile": {"name": user.name, "email": user.email},
        "goals": [{"id": x.id, "dimension": x.dimension, "title": x.title, "description": x.description, "target_date": x.target_date, "status": x.status} for x in goals],
        "tasks": [{"id": x.id, "goal_id": x.goal_id, "dimension": x.dimension, "title": x.title, "due_date": x.due_date, "priority": x.priority, "done": x.done} for x in tasks],
        "habits": [{"id": x.id, "dimension": x.dimension, "title": x.title, "frequency": x.frequency} for x in habits],
        "habit_checkins": [{"habit_id": x.habit_id, "date": x.checkin_date, "done": x.done} for x in checkins],
        "journal_entries": [{"id": x.id, "date": x.entry_date, "mood": x.mood, "content": x.content} for x in journal],
        "transactions": [{"id": x.id, "kind": x.kind, "amount": x.amount, "category": x.category, "note": x.note, "date": x.transaction_date} for x in transactions],
        "workouts": [{"id": x.id, "date": x.workout_date, "exercise": x.exercise, "sets": x.sets, "reps": x.reps, "weight_kg": x.weight_kg, "duration_minutes": x.duration_minutes, "notes": x.notes} for x in workouts],
        "career_skills": [{"id": x.id, "name": x.name, "category": x.category, "level": x.level, "target_level": x.target_level, "weekly_hours": x.weekly_hours, "notes": x.notes} for x in skills],
        "monthly_budgets": [{"id": x.id, "month": x.month, "category": x.category, "limit_amount": x.limit_amount} for x in budgets],
        "savings_goals": [{"id": x.id, "title": x.title, "target_amount": x.target_amount, "saved_amount": x.saved_amount, "target_date": x.target_date} for x in savings],
        "subscriptions": [{"plan_code": x.plan_code, "status": x.status, "created_at": x.created_at.isoformat()} for x in subscriptions],
        "module_records": [{"id": x.id, "module_key": x.module_key, "title": x.title, "description": x.description, "status": x.status, "due_date": x.due_date, "details": json.loads(x.details_json or "{}")} for x in module_records],
    }


@app.delete("/account")
def delete_account(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Permanently delete the authenticated user's account and all associated personal data."""
    user_id = user.id
    for model in (ModuleRecord, WorkoutLog, CareerSkill, MonthlyBudget, SavingsGoal, HabitCheckin, JournalEntry, Transaction, Task, Habit, Goal, BillingSubscription, SessionToken):
        db.query(model).filter(model.user_id == user_id).delete(synchronize_session=False)
    db.delete(user)
    db.commit()
    return {"deleted": True}


# --- Razorpay subscriptions ---
BILLING_PLANS = {
    "starter": {"name": "Founding Member", "amount_inr": 99, "env": "RAZORPAY_PLAN_ID_STARTER"},
    "pro": {"name": "Pro", "amount_inr": 299, "env": "RAZORPAY_PLAN_ID_PRO"},
    "premium": {"name": "Premium", "amount_inr": 599, "env": "RAZORPAY_PLAN_ID_PREMIUM"},
}

class BillingCheckoutIn(BaseModel):
    plan_code: str = Field(pattern="^(starter|pro|premium)$")

class BillingVerifyIn(BaseModel):
    subscription_id: str = Field(min_length=8, max_length=100)
    razorpay_payment_id: str = Field(min_length=8, max_length=100)
    razorpay_signature: str = Field(min_length=32, max_length=256)

@app.get("/billing/plans")
def billing_plans():
    return [{"code": "free", "name": "Free", "amount_inr": 0, "billing": "free", "checkout_enabled": True},
            *[{"code": code, "name": plan["name"], "amount_inr": plan["amount_inr"], "billing": "monthly",
               "checkout_enabled": bool(os.getenv("LIFE_OS_BILLING_ENABLED", "").lower() == "true"
                                        and os.getenv("RAZORPAY_KEY_ID") and os.getenv("RAZORPAY_KEY_SECRET")
                                        and os.getenv("RAZORPAY_WEBHOOK_SECRET") and os.getenv(plan["env"]))}
              for code, plan in BILLING_PLANS.items()]]

@app.get("/billing/me")
def billing_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    subscription = db.scalar(select(BillingSubscription).where(
        BillingSubscription.user_id == user.id,
        BillingSubscription.status.in_(["active", "authenticated", "created", "pending", "halted"])
    ).order_by(BillingSubscription.id.desc()))
    if not subscription:
        return {"plan_code": "free", "status": "free"}
    plan = BILLING_PLANS.get(subscription.plan_code, {})
    return {"plan_code": subscription.plan_code, "plan_name": plan.get("name", subscription.plan_code),
            "status": subscription.status, "razorpay_subscription_id": subscription.razorpay_subscription_id}

@app.post("/billing/checkout", status_code=201)
def create_billing_checkout(data: BillingCheckoutIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    key_id = os.getenv("RAZORPAY_KEY_ID")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    plan = BILLING_PLANS[data.plan_code]
    plan_id = os.getenv(plan["env"])
    if (os.getenv("LIFE_OS_BILLING_ENABLED", "").lower() != "true" or not key_id or not key_secret
            or not os.getenv("RAZORPAY_WEBHOOK_SECRET") or not plan_id):
        raise HTTPException(status_code=503, detail="Paid checkout is not enabled yet. LIFE OS beta remains free.")
    existing = db.scalar(select(BillingSubscription).where(
        BillingSubscription.user_id == user.id,
        BillingSubscription.status.in_(["active", "authenticated", "created", "pending", "halted"])
    ))
    if existing and existing.status in {"active", "authenticated", "halted"}:
        raise HTTPException(status_code=409, detail="You already have an active paid subscription.")
    if existing and existing.status in {"created", "pending"}:
        raise HTTPException(status_code=409, detail="A subscription checkout is already pending. Complete or cancel it before starting another.")
    payload = {
        "plan_id": plan_id,
        "total_count": 120,
        "quantity": 1,
        "customer_notify": 1,
        "notes": {"life_os_user_id": str(user.id), "plan_code": data.plan_code}
    }
    try:
        response = requests.post("https://api.razorpay.com/v1/subscriptions", json=payload,
                                 auth=(key_id, key_secret), timeout=15)
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Could not reach the payment provider. Please try again.")
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail="Payment provider could not create the subscription. Check plan configuration.")
    result = response.json()
    subscription_id = result.get("id")
    if not subscription_id:
        raise HTTPException(status_code=502, detail="Payment provider did not return a subscription ID.")
    db.add(BillingSubscription(user_id=user.id, razorpay_subscription_id=subscription_id,
                               plan_code=data.plan_code, status=result.get("status", "created")))
    db.commit()
    return {"subscription_id": subscription_id, "key_id": key_id,
            "checkout_url": result.get("short_url"), "status": result.get("status", "created"),
            "plan_code": data.plan_code, "plan_name": plan["name"], "amount_inr": plan["amount_inr"]}

@app.post("/billing/verify")
def verify_billing_checkout(data: BillingVerifyIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Verify Razorpay Checkout's subscription authentication signature for this user's pending subscription."""
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    if not key_secret:
        raise HTTPException(status_code=503, detail="Payment verification is not configured.")
    subscription = db.scalar(select(BillingSubscription).where(
        BillingSubscription.user_id == user.id,
        BillingSubscription.razorpay_subscription_id == data.subscription_id
    ))
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found for this account.")
    message = f"{data.razorpay_payment_id}|{subscription.razorpay_subscription_id}".encode()
    expected = hmac.new(key_secret.encode(), message, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, data.razorpay_signature):
        raise HTTPException(status_code=400, detail="Payment signature could not be verified.")
    if subscription.status not in {"active", "cancelled", "completed"}:
        subscription.status = "authenticated"
        db.commit()
    return {"verified": True, "status": subscription.status,
            "message": "Payment signature verified. Subscription activation is confirmed by Razorpay webhook."}

@app.post("/billing/cancel")
def cancel_billing_subscription(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    key_id = os.getenv("RAZORPAY_KEY_ID")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    subscription = db.scalar(select(BillingSubscription).where(
        BillingSubscription.user_id == user.id,
        BillingSubscription.status.in_(["active", "authenticated", "created", "pending", "halted"])
    ).order_by(BillingSubscription.id.desc()))
    if not subscription:
        raise HTTPException(status_code=404, detail="No cancellable subscription was found.")
    if not key_id or not key_secret:
        raise HTTPException(status_code=503, detail="Subscription management is not configured.")
    try:
        response = requests.post(
            f"https://api.razorpay.com/v1/subscriptions/{subscription.razorpay_subscription_id}/cancel",
            json={"cancel_at_cycle_end": 0}, auth=(key_id, key_secret), timeout=15
        )
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Could not reach the payment provider. Please try again.")
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail="Payment provider could not cancel this subscription.")
    result = response.json()
    subscription.status = result.get("status", "cancelled")
    db.commit()
    return {"cancelled": subscription.status == "cancelled", "status": subscription.status}

@app.post("/billing/webhook")
async def razorpay_billing_webhook(request: Request, db: Session = Depends(get_db)):
    webhook_secret = os.getenv("RAZORPAY_WEBHOOK_SECRET")
    if not webhook_secret:
        raise HTTPException(status_code=503, detail="Billing webhook is not configured.")
    raw_body = await request.body()
    signature = request.headers.get("x-razorpay-signature", "")
    expected = hmac.new(webhook_secret.encode(), raw_body, hashlib.sha256).hexdigest()
    if not signature or not hmac.compare_digest(expected, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature.")
    try:
        payload = json.loads(raw_body)
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Invalid webhook payload.")
    event_id = request.headers.get("x-razorpay-event-id") or hashlib.sha256(raw_body).hexdigest()
    if db.scalar(select(BillingWebhookEvent).where(BillingWebhookEvent.event_id == event_id)):
        return {"received": True, "duplicate": True}
    event_type = payload.get("event", "unknown")
    entity = payload.get("payload", {}).get("subscription", {}).get("entity", {})
    subscription_id = entity.get("id")
    if subscription_id:
        subscription = db.scalar(select(BillingSubscription).where(
            BillingSubscription.razorpay_subscription_id == subscription_id))
        if subscription:
            status_map = {
                "subscription.activated": "active", "subscription.charged": "active",
                "subscription.authenticated": "authenticated", "subscription.pending": "pending",
                "subscription.halted": "halted", "subscription.paused": "paused",
                "subscription.resumed": "active", "subscription.cancelled": "cancelled",
                "subscription.completed": "completed"
            }
            if event_type in status_map:
                subscription.status = status_map[event_type]
            elif event_type == "subscription.updated" and entity.get("status") in {
                "created", "authenticated", "active", "pending", "halted", "paused", "cancelled", "completed"
            }:
                subscription.status = entity["status"]
    db.add(BillingWebhookEvent(event_id=event_id, event_type=event_type))
    db.commit()
    return {"received": True}

