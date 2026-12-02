# Kanban Studio

Project management app: Next.js frontend, FastAPI backend, SQLite, AI chat via OpenRouter. Runs in Docker.

Requires Docker and a `.env` file in the project root with `GEMINI_API_KEY`.

## Run

Mac / Linux:

```sh
./scripts/start.sh
./scripts/stop.sh
```

Windows (PowerShell):

```powershell
.\scripts\start.ps1
.\scripts\stop.ps1
```

App: http://localhost:8000

## Tests

With the app running (e2e tests reset the `user` board to the sample data):

```sh
docker exec pm uv run pytest
./scripts/test-frontend.sh   # or .\scripts\test-frontend.ps1
```

Live AI tests: `docker exec pm uv run pytest -m live`, and set `LIVE_AI=1` before the frontend test script.

## Deploy

`render.yaml` deploys the Docker image to Render (free plan). The SQLite board resets when the service restarts.
