# Backend

FastAPI app managed with uv (Python 3.13). Runs in Docker on port 8000.

- `app/main.py` - FastAPI app. `/api/*` routes, then the static site mounted at `/`.
- `app/board.py` - Pydantic `Board`/`Column`/`Card` models with consistency validation, and `DEFAULT_BOARD`
- `app/db.py` - stdlib sqlite3; `connect()` creates the DB file and tables if missing (path from `DB_PATH`, default `/app/data/app.db`); `get_board` (creates user and default board on first access), `save_board`. See `docs/DATABASE.md`
- `app/static/` - the Next.js static export, copied in during the Docker build (not in git)
- `app/ai.py` - Gemini client (OpenAI SDK, Gemini OpenAI-compatible endpoint, `GEMINI_API_KEY`), `MODEL`, `ask(prompt)`, `chat(messages)` (Structured Outputs via `chat.completions.parse` into `AIResponse`)
- `app/chat.py` - `SYSTEM_PROMPT`, `Operation`/`AIResponse`/`Message` models, `build_messages` (system + history + board JSON with the user message), `apply_operations` (create/update/move/delete; invalid ops skipped)
- `tests/` - pytest tests using FastAPI `TestClient`; `conftest.py` points `DB_PATH` at a temp file per test and provides a signed-in `client`

## Routes

- `GET /api/health` - `{"status": "ok"}`
- `POST /api/login` - `{username, password}`; hardcoded `user`/`password`; sets signed session cookie (Starlette `SessionMiddleware`, secret from `SESSION_SECRET`, dev default)
- `POST /api/logout` - clears session
- `GET /api/me` - `{username}` or 401. `current_user` dependency guards protected routes
- `GET /api/board` - the signed-in user's board
- `PUT /api/board` - replace the whole board (422 if invalid)
- `POST /api/chat` - `{message, history}` -> `{reply, board}`; applies AI operations and saves the board if any

## Tests

Run in the container: `docker exec pm uv run pytest`. Live AI tests are marked `live` and skipped by default; run with `docker exec pm uv run pytest -m live`.
