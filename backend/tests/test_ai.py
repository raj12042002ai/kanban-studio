import pytest
from fastapi.testclient import TestClient

from app import ai, db
from app.board import DEFAULT_BOARD
from app.chat import AIResponse, Message, Operation, apply_operations, build_messages
from app.main import app


def op(type, card_id=None, column_id=None, title=None, details=None, position=None):
    return Operation(
        type=type, card_id=card_id, column_id=column_id, title=title, details=details, position=position
    )


def column(board, column_id):
    return next(c for c in board.columns if c.id == column_id)


# apply_operations


def test_create_appends_to_column():
    board = apply_operations(DEFAULT_BOARD, [op("create", column_id="col-done", title="New", details="D")])
    new_id = column(board, "col-done").cardIds[-1]
    assert board.cards[new_id].title == "New"
    assert board.cards[new_id].details == "D"


def test_create_at_position():
    board = apply_operations(DEFAULT_BOARD, [op("create", column_id="col-backlog", title="Top", position=0)])
    assert board.cards[column(board, "col-backlog").cardIds[0]].title == "Top"


def test_update_changes_only_given_fields():
    board = apply_operations(DEFAULT_BOARD, [op("update", card_id="card-1", title="Renamed")])
    assert board.cards["card-1"].title == "Renamed"
    assert board.cards["card-1"].details == DEFAULT_BOARD.cards["card-1"].details


def test_move_between_columns():
    board = apply_operations(DEFAULT_BOARD, [op("move", card_id="card-1", column_id="col-done", position=0)])
    assert "card-1" not in column(board, "col-backlog").cardIds
    assert column(board, "col-done").cardIds[0] == "card-1"


def test_delete():
    board = apply_operations(DEFAULT_BOARD, [op("delete", card_id="card-1")])
    assert "card-1" not in board.cards
    assert "card-1" not in column(board, "col-backlog").cardIds


def test_multiple_operations_in_order():
    board = apply_operations(
        DEFAULT_BOARD,
        [
            op("move", card_id="card-2", column_id="col-review"),
            op("update", card_id="card-2", details="Checked"),
            op("delete", card_id="card-8"),
        ],
    )
    assert column(board, "col-review").cardIds[-1] == "card-2"
    assert board.cards["card-2"].details == "Checked"
    assert "card-8" not in board.cards


def test_invalid_operations_are_skipped():
    board = apply_operations(
        DEFAULT_BOARD,
        [
            op("delete", card_id="nope"),
            op("move", card_id="card-1", column_id="col-nope"),
            op("create", column_id="col-nope", title="X"),
            op("create", column_id="col-done", title=None),
            op("update", card_id="nope", title="X"),
        ],
    )
    assert board == DEFAULT_BOARD


def test_does_not_mutate_input():
    apply_operations(DEFAULT_BOARD, [op("delete", card_id="card-1")])
    assert "card-1" in DEFAULT_BOARD.cards


def test_build_messages_includes_board_and_history():
    history = [Message(role="user", content="hi"), Message(role="assistant", content="hello")]
    messages = build_messages(DEFAULT_BOARD, "add a card", history)
    assert messages[0]["role"] == "system"
    assert messages[1:3] == [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]
    assert messages[-1]["role"] == "user"
    assert "card-1" in messages[-1]["content"]
    assert messages[-1]["content"].endswith("add a card")


# /api/chat


def test_chat_requires_login():
    assert TestClient(app).post("/api/chat", json={"message": "hi"}).status_code == 401


def test_chat_without_operations(client, monkeypatch):
    calls = []
    monkeypatch.setattr(ai, "chat", lambda m: calls.append(m) or AIResponse(reply="Hi!", operations=[]))
    response = client.post(
        "/api/chat",
        json={"message": "hello", "history": [{"role": "user", "content": "earlier"}]},
    )
    assert response.json() == {"reply": "Hi!", "board": DEFAULT_BOARD.model_dump()}
    assert calls[0][1] == {"role": "user", "content": "earlier"}


def test_chat_applies_and_saves_operations(client, monkeypatch):
    monkeypatch.setattr(
        ai,
        "chat",
        lambda m: AIResponse(reply="Done", operations=[op("move", card_id="card-1", column_id="col-done")]),
    )
    response = client.post("/api/chat", json={"message": "move it"})
    body = response.json()
    assert body["reply"] == "Done"
    assert body["board"]["columns"][4]["cardIds"][-1] == "card-1"
    assert column(db.get_board("user"), "col-done").cardIds[-1] == "card-1"


@pytest.mark.live
def test_live_two_plus_two():
    assert "4" in ai.ask("What is 2+2? Reply with just the number.")


@pytest.mark.live
def test_live_chat_creates_card(client):
    response = client.post(
        "/api/chat",
        json={"message": "Add a card titled 'Write release notes' to the Done column."},
    )
    board = response.json()["board"]
    done = next(c for c in board["columns"] if c["id"] == "col-done")
    assert any(board["cards"][i]["title"] == "Write release notes" for i in done["cardIds"])


@pytest.mark.live
def test_live_chat_no_change(client):
    response = client.post("/api/chat", json={"message": "How many cards are in Backlog?"})
    body = response.json()
    assert "2" in body["reply"] or "two" in body["reply"].lower()
    assert body["board"] == DEFAULT_BOARD.model_dump()
