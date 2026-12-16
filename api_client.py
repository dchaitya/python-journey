import requests


def get_user(user_id: int) -> dict | None:
    try:
        response = requests.get(
            f"https://jsonplaceholder.typicode.com/users/{user_id}",
            timeout=10
        )
    except requests.RequestException:
        return None
    
    if response.status_code != 200:
        return None
    
    data = response.json()
    return {
        "name": data["name"],
        "email": data["email"],
        "company": data["company"]["name"],
    }
    
