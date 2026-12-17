from fastapi import FastAPI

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
    for user in users:
        if user["id"] == user_id:
            return user
    return {"error": "user not found"}


@app.get("/users")
def list_users(active: bool | None = None, limit: int = 10, search: str | None = None) -> list[dict]:
    result = users
    if search is not None:
        result = [u for u in result if search.lower() in u["name"].lower()]
    if active is not None:
        result = [u for u in result if u["active"] == active]
    
    return result[:limit]

    