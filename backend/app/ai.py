import os

from openai import OpenAI

from app.chat import AIResponse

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


def chat(messages: list[dict]) -> AIResponse:
    response = get_client().chat.completions.parse(
        model=MODEL, messages=messages, response_format=AIResponse
    )
    return response.choices[0].message.parsed
