from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import UserDB
from routers.users import UserOut
from security import create_access_token, decode_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


def credentials_error() -> HTTPException:
    # One identical error for every failure -- unknown email, wrong
    # password, bad token. Different messages would tell an attacker
    # which emails are registered.
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect email or password",
        headers={"WWW-Authenticate": "Bearer"},
    )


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


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> UserDB:
    """Dependency for protected routes: token -> the logged-in user.

    Day 29 uses this to lock expense routes to their owner.
    """
    user_id = decode_access_token(token)
    if user_id is None:
        raise credentials_error()
    user = db.get(UserDB, user_id)
    if user is None:  # valid token, but the user was deleted since
        raise credentials_error()
    return user


@router.get("/me", response_model=UserOut)
def read_me(current_user: UserDB = Depends(get_current_user)) -> UserDB:
    return current_user