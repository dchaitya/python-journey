import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def ask(question: str) -> str:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction="You are a concise tutor. Answer in at most 3 sentences.",
            temperature=1.5,
        ),
        contents=question,
    )
    usage = response.usage_metadata
    print(f"[tokens: in={usage.prompt_token_count} out={usage.candidates_token_count}]")
    return response.text


if __name__ == "__main__":
    print(ask("What is an API?"))