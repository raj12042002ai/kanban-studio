# Project Plan

## Decisions (agreed with user)

- Next.js is built as a static export (`output: "export"`) in a Node build stage of a multi-stage Dockerfile; FastAPI serves the files at `/`.
- Sign in: backend checks hardcoded `user` / `password` and sets a signed session cookie (Starlette `SessionMiddleware`). All `/api` routes except login require the session.
- Database: SQLite file at `/app/data/app.db` (Docker volume), created on startup if missing. Each user's board is stored as one JSON document in a `boards` table.
- AI: Google Gemini via its OpenAI-compatible endpoint and the `openai` Python SDK, model `gemini-flash-lite-latest` (changed from OpenRouter at the user's request). The model returns Structured Outputs: a reply plus an optional list of card operations (create / update / move / delete). The backend validates and applies the operations, saves, and returns the reply and the full updated board.
- Chat history is kept in frontend state only and sent with each request (it resets on reload).
- Column renames are saved when the field loses focus or Enter is pressed, not on every keystroke.
- Card editing (title and details) is added to the frontend.
- All tests run inside containers. The agent commits at the end of each part.
- Single container, port 8000. No docker compose.

## Target layout

```
backend/            FastAPI app (uv project): app/main.py, app/db.py, app/ai.py, tests/
frontend/           Next.js app (static export)
scripts/            start.sh, stop.sh (Mac/Linux), start.ps1, stop.ps1 (PC)
Dockerfile          stage 1: node build of frontend; stage 2: python + uv, serves backend + static
docs/               PLAN.md, DATABASE.md, schema.json
```

## Test commands (all in Docker)

- Backend: `docker exec pm uv run pytest`
- Frontend unit: `docker run --rm -v ./frontend:/app -w /app node:24 sh -c "npm ci && npm run test:unit"` (wrapped in a script)
- E2E: Playwright image (`mcr.microsoft.com/playwright`) run against the running app on port 8000

---

## Part 1: Plan

- [x] Review existing frontend code
- [x] Write `frontend/AGENTS.md` describing the existing code
- [x] Expand this plan with substeps, tests and success criteria
- [x] User reviews and approves the plan

Success: user approves this document.

## Part 2: Scaffolding

- [x] `backend/` uv project (`pyproject.toml`, `uv.lock`) with FastAPI, uvicorn; pytest + httpx as dev deps
- [x] `backend/app/main.py`: `GET /api/health` returns `{"status": "ok"}`; serves a placeholder `static/index.html` at `/` that calls `/api/health` and shows the result
- [x] `Dockerfile` (python + uv, `uv sync --frozen`, uvicorn on port 8000)
- [x] `scripts/start.sh`, `scripts/stop.sh`, `scripts/start.ps1`, `scripts/stop.ps1`: build image, run container `pm` with `--env-file .env`, data volume, port 8000; stop removes the container
- [x] `.dockerignore`; add `frontend/test-results/` to `.gitignore`
- [x] Update `backend/AGENTS.md` and `scripts/AGENTS.md`
- [x] Minimal root `README.md` (how to start/stop)

Tests: pytest for `/api/health` and `/` returning HTML.
Success: `scripts/start` brings the app up; `http://localhost:8000` shows hello world and the API call result; `scripts/stop` stops it; pytest passes in the container.

## Part 3: Add in Frontend

- [x] `next.config.ts`: `output: "export"`, `images.unoptimized`
- [x] Dockerfile stage 1: `node:24` runs `npm ci && npm run build`; stage 2 copies `frontend/out` into the backend static dir
- [x] FastAPI mounts the static export at `/` (after `/api` routes)
- [x] Add card editing: Edit button on a card switches to inline title/details inputs with Save/Cancel
- [x] Column rename commits on blur / Enter (local state while typing)
- [x] Playwright config: `baseURL` from env (default `http://127.0.0.1:8000`), no dev webServer when targeting the container
- [x] Script `scripts/test-frontend.sh` / `.ps1` to run unit and e2e tests in containers

Tests: existing unit tests pass; new unit tests for card edit and rename-on-blur; e2e for load, add, edit, delete, drag, rename against the container.
Success: `http://localhost:8000/` shows the Kanban board from the container; all frontend tests pass.

## Part 4: Fake user sign in

- [x] Backend: `POST /api/login` (checks `user`/`password`, sets session), `POST /api/logout`, `GET /api/me` (401 if not signed in). Session secret from env with a local default.
- [x] Frontend: on load call `/api/me`; show a login form if 401, else the board. Logout button in the header. Error message on bad credentials.

Tests: pytest for login success/failure, logout, `/api/me` with and without session. Unit tests for login form and logout. E2E: wrong password shows error; correct login shows board; logout returns to login; reload keeps session.
Success: board is only reachable after signing in; logout works.

## Part 5: Database modeling

- [x] `docs/schema.json`: tables and the board JSON shape
  - `users(id INTEGER PK, username TEXT UNIQUE)`
  - `boards(id INTEGER PK, user_id INTEGER UNIQUE FK, data TEXT JSON, updated_at TEXT)`
  - `data` uses the frontend `BoardData` shape: `{columns: [{id, title, cardIds}], cards: {id: {id, title, details}}}`
- [x] `docs/DATABASE.md`: approach (stdlib `sqlite3`, create tables if missing, seed `user` and a default board on first access, whole-board read/write)
- [x] User signs off

Success: user approves the schema.

## Part 6: Backend

- [x] `backend/app/db.py`: init DB on startup, `get_board(username)`, `save_board(username, board)`; creates user and default board if missing
- [x] Pydantic models for `Board`, `Column`, `Card`; validate that every `cardId` exists in `cards` and appears in exactly one column, and that there are 5 columns
- [x] `GET /api/board` and `PUT /api/board` (full board), both require session

Tests (pytest, temp DB per test): DB file created when missing; default board returned for a new user; PUT then GET round-trips; invalid boards rejected with 422; unauthenticated requests get 401; data persists across app restarts (same DB file).
Success: all backend tests pass in the container.

## Part 7: Frontend + Backend

- [x] `src/lib/api.ts`: `fetchBoard`, `saveBoard`
- [x] `KanbanBoard` loads the board from the API after sign in (loading state) and saves the full board after each change (move, add, edit, delete, rename)
- [x] Remove `initialData` from the frontend (default board now comes from the backend)

Tests: unit tests with mocked `fetch` (loads, saves on each action). E2E: make each change, reload the page, change is still there; restart the container, change is still there.
Success: the board is persistent per user.

## Part 8: AI connectivity

- [x] Add `openai` dependency; `backend/app/ai.py` creates a client with the Gemini OpenAI-compatible `base_url` and `GEMINI_API_KEY`
- [x] Temporary route `POST /api/ai/test` that asks "What is 2+2?" and returns the answer

Tests: pytest with a mocked client for the route; one live test (marked, run manually in the container) asserting the answer contains "4".
Success: the live call returns 4 from the container.

## Part 9: AI with board context and Structured Outputs

- [x] `POST /api/chat` with `{message, history: [{role, content}]}`
- [x] System prompt explains the board and the operations; the user message includes the current board JSON
- [x] `response_format` JSON schema (strict): `{reply: string, operations: [{type: "create"|"update"|"move"|"delete", card_id, column_id, title, details, position}]}` (nullable fields where not used)
- [x] Apply operations to the board in order, validate, save; return `{reply, board}`. Invalid operations (unknown ids) are skipped and the reply is still returned.
- [x] Remove the `/api/ai/test` route

Tests: pytest with a mocked AI response for each operation type, multiple operations in one response, no operations, invalid ids, history passed through; one live test asking the AI to add a card and checking the saved board.
Success: chat requests change the stored board correctly.

## Part 10: AI chat sidebar

- [ ] `ChatSidebar` component: message list, input, send button (purple), loading indicator; collapsible on the right of the board
- [ ] On response, append the reply and replace board state with the returned board
- [ ] Styling matches the color scheme

Tests: unit tests with mocked `/api/chat` (sends message and history, renders reply, updates board). E2E with route interception for a deterministic board update; one live e2e run manually.
Success: a user can ask the AI to create, edit, move or delete cards and the board updates without reloading.
