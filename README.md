# Kanban Studio

Project management app: Next.js frontend, FastAPI backend, SQLite, AI chat via OpenRouter. Runs in Docker.

Requires Docker and a `.env` file in the project root with `OPENROUTER_API_KEY`.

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
