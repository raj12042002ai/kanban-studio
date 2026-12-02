# Backend

FastAPI app managed with uv (Python 3.13). Runs in Docker on port 8000.

- `app/main.py` - FastAPI app. `/api/*` routes, then the static site mounted at `/`.
- `app/board.py` - Pydantic `Board`/`Column`/`Card` models with consistency validation, and `DEFAULT_BOARD`
- `app/db.py` - stdlib sqlite3; `connect()` creates the DB file and tables if missing (path from `DB_PATH`, default `/app/data/app.db`); `get_board` (creates user and default board on first access), `save_board`. See `docs/DATABASE.md`
- `app/static/` - the Next.js static export, copied in during the Docker build (not in git)
- `tests/` - pytest tests using FastAPI `TestClient`; `conftest.py` points `DB_PATH` at a temp file per test and provides a signed-in `client`

## Routes

- `GET /api/health` - `{"status": "ok"}`
- `POST /api/login` - `{username, password}`; hardcoded `user`/`password`; sets signed session cookie (Starlette `SessionMiddleware`, secret from `SESSION_SECRET`, dev default)
- `POST /api/logout` - clears session
- `GET /api/me` - `{username}` or 401. `current_user` dependency guards protected routes
- `GET /api/board` - the signed-in user's board
- `PUT /api/board` - replace the whole board (422 if invalid)

## Tests

Run in the container: `docker exec pm uv run pytest`
