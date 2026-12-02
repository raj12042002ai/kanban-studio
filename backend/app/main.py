import os
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

from app import ai, db
from app.board import Board

STATIC_DIR = Path(__file__).parent / "static"
USERNAME = "user"
PASSWORD = "password"

app = FastAPI()
app.add_middleware(
    SessionMiddleware, secret_key=os.environ.get("SESSION_SECRET", "dev-secret")
)


class Credentials(BaseModel):
    username: str
    password: str


def current_user(request: Request) -> str:
    username = request.session.get("username")
    if not username:
        raise HTTPException(status_code=401, detail="Not signed in")
    return username


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/login")
def login(credentials: Credentials, request: Request):
    if credentials.username != USERNAME or credentials.password != PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    request.session["username"] = credentials.username
    return {"username": credentials.username}


@app.post("/api/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@app.get("/api/me")
def me(username: str = Depends(current_user)):
    return {"username": username}


@app.get("/api/board")
def read_board(username: str = Depends(current_user)) -> Board:
    return db.get_board(username)


@app.put("/api/board")
def write_board(board: Board, username: str = Depends(current_user)) -> Board:
    db.save_board(username, board)
    return board


@app.post("/api/ai/test")
def ai_test(username: str = Depends(current_user)):
    return {"answer": ai.ask("What is 2+2? Reply with just the number.")}


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
