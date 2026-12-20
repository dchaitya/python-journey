from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


users = [
    {"id": 1, "name": "Chaitya", "active": True},
    {"id": 2, "name": "Meenakshi", "active": True},
    {"id": 3, "name": "Atul", "active": False},
]


@app.get("/users/{user_id}")
def get_user(user_id: int) -> dict:
    return find_user(user_id)


@app.get("/users")
def list_users(active: bool | None = None, limit: int = 10, search: str | None = None) -> list[dict]:
    result = users
    if search is not None:
        result = [u for u in result if search.lower() in u["name"].lower()]
    if active is not None:
        result = [u for u in result if u["active"] == active]
    
    return result[:limit]


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str
    age: int = Field(ge=0, le=120)
    skills: list[str] = []


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    skill_count: int


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    email: str | None = None
    age: int | None = Field(default=None, ge=0, le=120)
    skills: list[str] | None = None


def find_user(user_id: int) -> dict:
    for user in users:
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")


@app.put("/users/{user_id}")
def replace_user(user_id: int, payload: UserCreate) -> dict:
    user = find_user(user_id)
    user.update(payload.model_dump())
    return user


@app.patch("/users/{user_id}")
def update_user(user_id: int, payload: UserUpdate) -> dict:
    user = find_user(user_id)
    user.update(payload.model_dump(exclude_unset=True))
    return user


@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int) -> None:
    user = find_user(user_id)
    users.remove(user)


class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = "general"


class ExpenseOut(BaseModel):
    id: int
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = "general"


class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1)
    amount: float | None = Field(default=None, gt=0)
    category: str | None = None


expenses = []


@app.post("/expenses", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate) -> ExpenseOut:
    new_id = max((e["id"] for e in expenses), default=0) + 1
    expense = {"id": new_id, **payload.model_dump()}
    expenses.append(expense)
    return ExpenseOut(**expense)


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate) -> UserOut:
    new_id = max((u["id"] for u in users), default=0) + 1
    user = {"id": new_id, **payload.model_dump()}
    users.append(user)
    return UserOut(
        id=user["id"],
        name=user["name"],
        email=user["email"],
        skill_count=len(user["skills"]),
    )


def find_expense(expense_id: int) -> dict:
    for e in expenses:
        if e["id"] == expense_id:
            return e
    raise HTTPException(status_code=404, detail="Expense not found")


@app.put("/expenses/{expense_id}")
def replace_expense(expense_id: int, payload: ExpenseCreate) -> dict:
    e = find_expense(expense_id)
    e.update(payload.model_dump())
    return e


@app.patch("/expenses/{expense_id}")
def update_expense(expense_id: int, payload: ExpenseUpdate) -> dict:
    e = find_expense(expense_id)
    e.update(payload.model_dump(exclude_unset=True))
    return e


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int) -> None:
    expense = find_expense(expense_id)
    expenses.remove(expense)


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int) -> dict:
    return find_expense(expense_id)