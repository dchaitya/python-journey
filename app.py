from fastapi import FastAPI

from routers import expenses, users

app = FastAPI()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

app.include_router(users.router)
app.include_router(expenses.router)