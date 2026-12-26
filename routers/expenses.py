from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from routers.dependencies import get_current_user

from database import get_db
from models import ExpenseDB,UserDB

router = APIRouter(prefix="/expenses", tags=["expenses"])


class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = "general"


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


def find_expense(db: Session, expense_id: int, user_id: int) -> ExpenseDB:
    expense = db.get(ExpenseDB, expense_id)
    if expense is None or expense.user_id != user_id:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@router.post("", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> ExpenseDB:
    expense = ExpenseDB(**payload.model_dump(), user_id=current_user.id)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.get("", response_model=list[ExpenseOut])
def list_expenses(category: str | None = None, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> list[ExpenseDB]:
    query = select(ExpenseDB).where(ExpenseDB.user_id == current_user.id)
    if category is not None:
        query = query.where(ExpenseDB.category == category)
    return list(db.scalars(query).all())


@router.get("/{expense_id}", response_model=ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> ExpenseDB:
    return find_expense(db, expense_id,current_user.id)


@router.put("/{expense_id}", response_model=ExpenseOut)
def replace_expense(expense_id: int, payload: ExpenseCreate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> ExpenseDB:
    expense = find_expense(db, expense_id,current_user.id)
    for field, value in payload.model_dump().items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@router.patch("/{expense_id}", response_model=ExpenseOut)
def update_expense(expense_id: int, payload: ExpenseUpdate, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> ExpenseDB:
    expense = find_expense(db, expense_id,current_user.id)
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db), current_user: UserDB = Depends(get_current_user)) -> None:
    expense = find_expense(db, expense_id,current_user.id)
    db.delete(expense)
    db.commit()