from storage import load_users,save_users

team = [
    {"name": "Chaitya", "skills": ["python", "ml"]},
    {"name": "Atul", "skills": ["sql"]},
]

save_users(team, "users.json")
print(load_users("users.json"))
print(load_users("missing.json"))