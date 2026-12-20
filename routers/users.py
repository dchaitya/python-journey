from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/users", tags=["users"])


users = [
    {"id": 1, "name": "Chaitya", "active": True},
    {"id": 2, "name": "Meenakshi", "active": True},
    {"id": 3, "name": "Atul", "active": False},
]


@router.get("/{user_id}")
def get_user(user_id: int) -> dict:
    return find_user(user_id)


@router.get("")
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


@router.put("/{user_id}")
def replace_user(user_id: int, payload: UserCreate) -> dict:
    user = find_user(user_id)
    user.update(payload.model_dump())
    return user


@router.patch("/{user_id}")
def update_user(user_id: int, payload: UserUpdate) -> dict:
    user = find_user(user_id)
    user.update(payload.model_dump(exclude_unset=True))
    return user


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int) -> None:
    user = find_user(user_id)
    users.remove(user)


@router.post("/users", response_model=UserOut, status_code=201)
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
