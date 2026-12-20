from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/expenses", tags=["expenses"])

class ExpenseCreate(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = "general"


class ExpenseOut(BaseModel):
    id: int
    title: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = "general"


class ExpenseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1)
    amount: float | None = Field(default=None, gt=0)
    category: str | None = None


expenses = []


@router.post("/expenses", response_model=ExpenseOut, status_code=201)
def create_expense(payload: ExpenseCreate) -> ExpenseOut:
    new_id = max((e["id"] for e in expenses), default=0) + 1
    expense = {"id": new_id, **payload.model_dump()}
    expenses.append(expense)
    return ExpenseOut(**expense)


def find_expense(expense_id: int) -> dict:
    for e in expenses:
        if e["id"] == expense_id:
            return e
    raise HTTPException(status_code=404, detail="Expense not found")


@router.put("/expenses/{expense_id}")
def replace_expense(expense_id: int, payload: ExpenseCreate) -> dict:
    e = find_expense(expense_id)
    e.update(payload.model_dump())
    return e


@router.patch("/expenses/{expense_id}")
def update_expense(expense_id: int, payload: ExpenseUpdate) -> dict:
    e = find_expense(expense_id)
    e.update(payload.model_dump(exclude_unset=True))
    return e


@router.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int) -> None:
    expense = find_expense(expense_id)
    expenses.remove(expense)


@router.get("/expenses/{expense_id}")
def get_expense(expense_id: int) -> dict:
    return find_expense(expense_id)