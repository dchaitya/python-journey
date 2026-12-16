import json

def save_users(users: list[dict], filename: str) -> None:
    with open(filename, "w") as f:
        json.dump(users, f, indent=2)


def load_users(filename: str) -> list[dict]:
    try:
        with open(filename) as f:
            users = json.load(f)
        return users
    except (FileNotFoundError, json.JSONDecodeError):
        return []
