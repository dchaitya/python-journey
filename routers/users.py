from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from database import get_db
from models import UserDB, ExpenseDB
from routers.expenses import ExpenseOut
from security import hash_password
router = APIRouter(prefix="/users", tags=["users"])


class UserCreate(BaseModel):
    name: str
    email: str 
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    id: int
    name: str
    email: str

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    name: str | None = None
    email: str | None = None


def find_user(db: Session, user_id: int) -> UserDB:
    user = db.get(UserDB, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/{user_id}",response_model = UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)) -> UserDB:
    return find_user(db, user_id)


@router.get("", response_model = list[UserOut])
def list_users(db: Session = Depends(get_db)) -> list[UserDB]:
    return list(db.scalars(select(UserDB)).all())


@router.put("/{user_id}", response_model = UserOut)
def replace_user(user_id: int, payload: UserCreate,db: Session = Depends(get_db)) -> UserDB:
    user = find_user(db, user_id)
    for field, value in payload.model_dump().items():
        setattr(user, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    db.refresh(user)
    return user


@router.patch("/{user_id}",response_model = UserOut)
def update_user(user_id: int, payload: UserUpdate, db: Session = Depends(get_db)) -> UserDB:
    user = find_user(db, user_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user,field,value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=204)
def delete_user(user_id: int, db: Session = Depends(get_db)) -> None:
    user = find_user(db, user_id)
    db.delete(user)
    db.commit()


@router.post("", response_model = UserOut, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> UserDB:
   user = UserDB(**payload.model_dump(exclude={"password"}),
                 hashed_password=hash_password(payload.password),
                 )
   db.add(user)
   try:
       db.commit()
   except IntegrityError:
       db.rollback()
       raise HTTPException(status_code=409, detail="Email already registered")
   db.refresh(user)
   return user


@router.get("/{user_id}/expenses", response_model=list[ExpenseOut])
def get_expenses(user_id: int, db: Session = Depends(get_db)) -> list[ExpenseDB]:
    user = find_user(db, user_id)
    return user.expenses
