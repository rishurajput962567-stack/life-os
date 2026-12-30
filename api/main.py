        raise HTTPException(status_code=401, detail="Session expired or invalid", headers={"WWW-Authenticate": "Bearer"})
    user = db.get(User, session.user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    # Bound password size before Argon2 verification to avoid excessive CPU/memory work.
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