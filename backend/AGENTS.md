# Backend

FastAPI app managed with uv (Python 3.13). Runs in Docker on port 8000.

- `app/main.py` - FastAPI app. `/api/*` routes, then the static site mounted at `/`.
- `app/static/` - the Next.js static export, copied in during the Docker build (not in git)
- `tests/` - pytest tests using FastAPI `TestClient`

## Routes

- `GET /api/health` - `{"status": "ok"}`
- `POST /api/login` - `{username, password}`; hardcoded `user`/`password`; sets signed session cookie (Starlette `SessionMiddleware`, secret from `SESSION_SECRET`, dev default)
- `POST /api/logout` - clears session
- `GET /api/me` - `{username}` or 401. `current_user` dependency guards protected routes

## Tests

Run in the container: `docker exec pm uv run pytest`
