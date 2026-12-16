import json


def add_expense(expenses: list[dict], title: str, amount: float, category: str) -> list[dict]:
    title = title.strip().title()
    category = category.strip().lower()
    expense = {
        "title": title,
        "amount": amount,
        "category": category,
    }
    expenses.append(expense)
    return expenses


def total_amount(expenses: list[dict]) -> float:
    total = 0
    for e in expenses:
        total += e["amount"]
    return total


def totals_by_category(expenses: list[dict]) -> dict[str, float]:
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    return totals


def parse_amount(value: str) -> float | None:
    try:
        value = float(value)
    except ValueError:
        return None
    if value <= 0:
        return None
    return value


def save_expenses(expenses: list[dict], filename: str) -> None:
    with open(filename, "w") as f:
        json.dump(expenses, f, indent=2)


def load_expenses(filename: str) -> list[dict]:
    try:
        with open(filename) as f:
            expenses = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []
    return expenses


def main() -> None:
    expenses = load_expenses("expenses.json")
    while True:
        print("\n1. Add expense\n2. List expenses\n3. Totals by category\n4. Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            title = input("Title: ")
            amount = parse_amount(input("Amount: "))
            if amount is None:
                print("Invalid amount")
                continue
            category = input("Category: ")
            add_expense(expenses, title, amount, category)
            save_expenses(expenses, "expenses.json")
            print("Added.")
        elif choice == "2":
            if expenses:
                for i, e in enumerate(expenses, start=1):
                    print(f"{i}. {e}")
                total = total_amount(expenses)
                print(f"total expense is {total}")
            else:
                print("No expense stored")
        elif choice == "3":
            total = sorted(totals_by_category(expenses).items())
            for c, a in total:
                print(f"{c}: {a}")
        elif choice == "4":
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()