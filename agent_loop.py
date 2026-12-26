import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from sqlalchemy import func, select

from database import SessionLocal
from models import ExpenseDB

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


# --- The tools: plain Python functions. The model never runs these. ---
def get_total_by_category(category: str) -> float:
    with SessionLocal() as db:
        total = db.scalar(
            select(func.sum(ExpenseDB.amount)).where(
                ExpenseDB.category == category.lower()
            )
        )
    return float(total or 0.0)


def list_recent_expenses(limit: int) -> list[dict]:
    limit = max(1, min(int(limit), 20))  # never trust model args blindly
    with SessionLocal() as db:
        rows = db.scalars(
            select(ExpenseDB).order_by(ExpenseDB.id.desc()).limit(limit)
        ).all()
    return [
        {"title": row.title, "amount": row.amount, "category": row.category}
        for row in rows
    ]


TOOLS = {
    "get_total_by_category": get_total_by_category,
    "list_recent_expenses": list_recent_expenses,
}

# --- The menu: what we tell the model exists. Descriptions are instructions. ---
tool_menu = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="get_total_by_category",
            description=(
                "Total rupees the user has spent in one expense category. "
                "Use for questions like 'how much did I spend on food?'"
            ),
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "category": types.Schema(
                        type="STRING",
                        description="One of: food, travel, bills, shopping, other",
                    )
                },
                required=["category"],
            ),
        ),
        types.FunctionDeclaration(
            name="list_recent_expenses",
            description="The user's most recent expenses, newest first.",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "limit": types.Schema(
                        type="INTEGER",
                        description="How many expenses to return, 1 to 20",
                    )
                },
                required=["limit"],
            ),
        ),
    ]
)


def run_tool(call) -> dict:
    print(f"  [tool call] {call.name}({call.args})")
    function = TOOLS.get(call.name)
    if function is None:
        return {"error": f"Unknown tool: {call.name}"}
    try:
        return {"result": function(**call.args)}
    except Exception as error:
        return {"error": str(error)}

    
config = types.GenerateContentConfig(
    system_instruction=(
        "You answer questions about the user's expenses. "
        "Use the tools for any number; never guess amounts."
    ),
    temperature=0.0,
    tools=[tool_menu],
    # Manual mode: the SDK must not run tools behind our back.
    # We execute them ourselves so we can see (and control) every call.
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


def ask(question: str, max_steps: int = 5) -> str:
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]

    for step in range(1, max_steps + 1):
        print(f"step {step}")
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite", contents=contents, config=config
        )
        if not response.function_calls:      # done: answer in words
            return response.text
        contents.append(response.candidates[0].content)
        result_parts = [
            types.Part.from_function_response(
                name=call.name, response=run_tool(call)
            )
            for call in response.function_calls
        ]
        contents.append(types.Content(role="user", parts=result_parts))

    return f"Stopped after {max_steps} steps without a final answer."


if __name__ == "__main__":
    tests = [
        "What was my most recent expense, and how much have I spent in that category in total?",
        "How much have I spent on food and on travel? Give both totals.",
        "What is 15 percent of 200?",  # no tool needed: plain answer
    ]
    for test in tests:
        print(f"\nQ: {test}")
        print(f"A: {ask(test)}")

    print(ask(tests[0], max_steps=1))