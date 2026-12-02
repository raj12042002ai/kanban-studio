import pytest
from fastapi.testclient import TestClient

from app import ai
from app.main import app


def test_ai_test_requires_login():
    assert TestClient(app).post("/api/ai/test").status_code == 401


def test_ai_test_returns_answer(client, monkeypatch):
    prompts = []
    monkeypatch.setattr(ai, "ask", lambda prompt: prompts.append(prompt) or "4")
    response = client.post("/api/ai/test")
    assert response.json() == {"answer": "4"}
    assert "2+2" in prompts[0]


@pytest.mark.live
def test_live_two_plus_two():
    assert "4" in ai.ask("What is 2+2? Reply with just the number.")
