from fastapi import FastAPI
from routers import expenses, users
from database import Base, engine
import models

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(users.router)
app.include_router(expenses.router)