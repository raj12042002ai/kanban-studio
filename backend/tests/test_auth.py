from fastapi.testclient import TestClient

from app.main import app


def login(client, password="password"):
    return client.post("/api/login", json={"username": "user", "password": password})


def test_me_requires_login():
    assert TestClient(app).get("/api/me").status_code == 401


def test_login_success():
    client = TestClient(app)
    response = login(client)
    assert response.status_code == 200
    assert client.get("/api/me").json() == {"username": "user"}


def test_login_wrong_password():
    client = TestClient(app)
    assert login(client, "wrong").status_code == 401
    assert client.get("/api/me").status_code == 401


def test_logout():
    client = TestClient(app)
    login(client)
    assert client.post("/api/logout").status_code == 200
    assert client.get("/api/me").status_code == 401
