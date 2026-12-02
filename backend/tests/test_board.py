import copy

from fastapi.testclient import TestClient

from app import db
from app.board import DEFAULT_BOARD
from app.main import app


def default_json():
    return copy.deepcopy(DEFAULT_BOARD.model_dump())


def test_board_requires_login():
    client = TestClient(app)
    assert client.get("/api/board").status_code == 401
    assert client.put("/api/board", json=default_json()).status_code == 401


def test_creates_db_and_returns_default_board(client, db_path):
    assert not db_path.exists()
    response = client.get("/api/board")
    assert response.status_code == 200
    assert response.json() == default_json()
    assert db_path.exists()


def test_put_then_get_round_trips(client):
    board = default_json()
    board["columns"][0]["title"] = "Ideas"
    board["columns"][0]["cardIds"].remove("card-1")
    board["columns"][1]["cardIds"].insert(0, "card-1")
    board["cards"]["card-2"]["title"] = "Edited"
    assert client.put("/api/board", json=board).status_code == 200
    assert client.get("/api/board").json() == board


def test_add_and_delete_cards(client):
    board = default_json()
    board["cards"]["card-9"] = {"id": "card-9", "title": "New", "details": ""}
    board["columns"][4]["cardIds"].append("card-9")
    del board["cards"]["card-3"]
    board["columns"][1]["cardIds"].remove("card-3")
    client.put("/api/board", json=board)
    assert client.get("/api/board").json() == board


def test_rejects_card_missing_from_cards(client):
    board = default_json()
    board["columns"][0]["cardIds"].append("card-99")
    assert client.put("/api/board", json=board).status_code == 422


def test_rejects_card_not_in_any_column(client):
    board = default_json()
    board["columns"][0]["cardIds"].remove("card-1")
    assert client.put("/api/board", json=board).status_code == 422


def test_rejects_duplicate_card(client):
    board = default_json()
    board["columns"][1]["cardIds"].append("card-1")
    assert client.put("/api/board", json=board).status_code == 422


def test_rejects_wrong_column_count(client):
    board = default_json()
    board["columns"].pop()
    assert client.put("/api/board", json=board).status_code == 422


def test_rejects_mismatched_card_key(client):
    board = default_json()
    board["cards"]["card-1"]["id"] = "other"
    assert client.put("/api/board", json=board).status_code == 422


def test_boards_are_per_user():
    board = DEFAULT_BOARD.model_copy(deep=True)
    board.columns[0].title = "Mine"
    db.save_board("alice", board)
    assert db.get_board("alice").columns[0].title == "Mine"
    assert db.get_board("bob").columns[0].title == "Backlog"


def test_persists_across_connections(client):
    board = default_json()
    board["columns"][2]["title"] = "Doing"
    client.put("/api/board", json=board)
    assert db.get_board("user").columns[2].title == "Doing"
