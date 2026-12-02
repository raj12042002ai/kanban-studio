import uuid
from typing import Literal

from pydantic import BaseModel

from app.board import Board, Card

SYSTEM_PROMPT = """You are the assistant inside a Kanban project management app.
Each user message includes the current board as JSON: `columns` (ordered, each with ordered `cardIds`) and `cards` (keyed by id).
Answer the user in `reply`. When the user asks to change the board, also return `operations`, applied in order:
- create: column_id, title, details (optional), position (optional, 0-based; default end)
- update: card_id, title and/or details (null leaves a field unchanged)
- move: card_id, column_id, position (optional, 0-based; default end)
- delete: card_id
Use ids exactly as they appear in the board JSON. Set unused fields to null.
Return an empty operations list when no change is requested. Columns cannot be added, removed or renamed."""


class Operation(BaseModel):
    type: Literal["create", "update", "move", "delete"]
    card_id: str | None
    column_id: str | None
    title: str | None
    details: str | None
    position: int | None


class AIResponse(BaseModel):
    reply: str
    operations: list[Operation]


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


def build_messages(board: Board, message: str, history: list[Message]) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        *[m.model_dump() for m in history],
        {"role": "user", "content": f"Board:\n{board.model_dump_json()}\n\n{message}"},
    ]


def _insert(card_ids: list[str], card_id: str, position: int | None) -> None:
    card_ids.insert(len(card_ids) if position is None else max(0, position), card_id)


def apply_operations(board: Board, operations: list[Operation]) -> Board:
    board = board.model_copy(deep=True)
    columns = {column.id: column for column in board.columns}

    def column_of(card_id: str):
        return next(c for c in board.columns if card_id in c.cardIds)

    for op in operations:
        if op.type == "create" and op.column_id in columns and op.title:
            card_id = f"card-{uuid.uuid4().hex[:8]}"
            board.cards[card_id] = Card(id=card_id, title=op.title, details=op.details or "")
            _insert(columns[op.column_id].cardIds, card_id, op.position)
        elif op.card_id not in board.cards:
            continue
        elif op.type == "update":
            card = board.cards[op.card_id]
            card.title = op.title or card.title
            card.details = card.details if op.details is None else op.details
        elif op.type == "move" and op.column_id in columns:
            column_of(op.card_id).cardIds.remove(op.card_id)
            _insert(columns[op.column_id].cardIds, op.card_id, op.position)
        elif op.type == "delete":
            column_of(op.card_id).cardIds.remove(op.card_id)
            del board.cards[op.card_id]

    return Board.model_validate(board.model_dump())
