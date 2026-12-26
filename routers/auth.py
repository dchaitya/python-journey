from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import UserDB
from routers.users import UserOut
from security import create_access_token, verify_password
from routers.dependencies import credentials_error, get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=Token)
def login(
    # OAuth2 spec calls the field "username" -- we put the email in it.
    # It arrives as form data, not JSON. That is what /docs expects.
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> Token:
    user = db.scalar(select(UserDB).where(UserDB.email == form.username))
    # verify_password returns False for pre-Day-26 users (hash is None),
    # so they get the same clean 401, never a 500.
    if user is None or not verify_password(form.password, user.hashed_password):
        raise credentials_error()
    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def read_me(current_user: UserDB = Depends(get_current_user)) -> UserDB:
    return current_user