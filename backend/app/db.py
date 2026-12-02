import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from app.board import DEFAULT_BOARD, Board

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS boards (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
    data TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    path = Path(os.environ.get("DB_PATH", "/app/data/app.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.executescript(SCHEMA)
        with conn:
            yield conn
    finally:
        conn.close()


def _user_id(conn: sqlite3.Connection, username: str) -> int:
    conn.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (username,))
    return conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()[0]


def _now() -> str:
    return datetime.now(UTC).isoformat()


def get_board(username: str) -> Board:
    with connect() as conn:
        user_id = _user_id(conn, username)
        row = conn.execute("SELECT data FROM boards WHERE user_id = ?", (user_id,)).fetchone()
        if row:
            return Board.model_validate_json(row[0])
        conn.execute(
            "INSERT INTO boards (user_id, data, updated_at) VALUES (?, ?, ?)",
            (user_id, DEFAULT_BOARD.model_dump_json(), _now()),
        )
        return DEFAULT_BOARD


def save_board(username: str, board: Board) -> None:
    with connect() as conn:
        user_id = _user_id(conn, username)
        conn.execute(
            "INSERT INTO boards (user_id, data, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at",
            (user_id, board.model_dump_json(), _now()),
        )
