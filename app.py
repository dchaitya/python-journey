from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root() -> dict:
    return {"message": "Hello, Chaitya"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}