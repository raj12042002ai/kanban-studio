# Backend

FastAPI app managed with uv (Python 3.13). Runs in Docker on port 8000.

- `app/main.py` - FastAPI app. `/api/*` routes, then the static site mounted at `/`.
- `app/static/` - static files served at `/` (placeholder hello world page for now; replaced by the Next.js export in Part 3)
- `tests/` - pytest tests using FastAPI `TestClient`

## Routes

- `GET /api/health` - `{"status": "ok"}`

## Tests

Run in the container: `docker exec pm uv run pytest`
