# Runs frontend unit and e2e tests in a Playwright container against the running app (start it first).
Set-Location (Join-Path $PSScriptRoot "..\frontend")
docker run --rm -v "${PWD}:/app" -v /app/node_modules -w /app `
  -e LIVE_AI -e BASE_URL=http://host.docker.internal:8000 --add-host=host.docker.internal:host-gateway `
  mcr.microsoft.com/playwright:v1.58.0-noble `
  sh -c "npm ci && npm run test:unit && npm run test:e2e"
exit $LASTEXITCODE
