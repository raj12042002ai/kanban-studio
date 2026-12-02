import os

from openai import OpenAI

MODEL = "gemini-flash-lite-latest"


def get_client() -> OpenAI:
    return OpenAI(
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        api_key=os.environ["GEMINI_API_KEY"],
    )


def ask(prompt: str) -> str:
    response = get_client().chat.completions.create(
        model=MODEL, messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
