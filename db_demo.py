from sqlalchemy import select

from database import Base, SessionLocal, engine
from models import ExpenseDB

Base.metadata.create_all(bind=engine)

db = SessionLocal()
db.add(ExpenseDB(title="biskt", amount=50.0, category="food"))
db.commit()

expenses = db.scalars(select(ExpenseDB)).all()
for expense in expenses:
    print(expense.id, expense.title, expense.amount, expense.category)
db.close()