from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import ExpenseDB,UserDB

router = APIRouter(prefix="/expenses", tags=["expenses"])


class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = "general"
    user_id: int


class ExpenseOut(BaseModel):
    id: int
    title: str
    amount: float
    category: str
    user_id: int

    model_config = {"from_attributes": True}


class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1)
    amount: float | None = Field(default=None, gt=0)
    category: str | None = None
    user_id: int | None = None


def find_expense(db: Session, expense_id: int) -> ExpenseDB:
    expense = db.get(ExpenseDB, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.post("", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate, db: Session = Depends(get_db)) -> ExpenseDB:
    if db.get(UserDB, payload.user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")
    expense = ExpenseDB(**payload.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.get("", response_model=list[ExpenseOut])
def list_expenses(category: str | None = None,db: Session = Depends(get_db)) -> list[ExpenseDB]:
    query = select(ExpenseDB)
    if category is not None:
        query = query.where(ExpenseDB.category == category)
    return list(db.scalars(query).all())


@router.get("/{expense_id}", response_model=ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db)) -> ExpenseDB:
    return find_expense(db, expense_id)


@router.put("/{expense_id}", response_model=ExpenseOut)
def replace_expense(expense_id: int, payload: ExpenseCreate, db: Session = Depends(get_db)) -> ExpenseDB:
    expense = find_expense(db, expense_id)
    if db.get(UserDB, payload.user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")
    for field, value in payload.model_dump().items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@router.patch("/{expense_id}", response_model=ExpenseOut)
def update_expense(expense_id: int, payload: ExpenseUpdate, db: Session = Depends(get_db)) -> ExpenseDB:
    expense = find_expense(db, expense_id)
    updates = payload.model_dump(exclude_unset=True)
    if "user_id" in updates and db.get(UserDB, updates["user_id"]) is None:
        raise HTTPException(status_code=404, detail="User not found")
    for field, value in updates.items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)) -> None:
    expense = find_expense(db, expense_id)
    db.delete(expense)
    db.commit()