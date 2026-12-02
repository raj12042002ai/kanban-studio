#!/usr/bin/env sh
# Runs frontend unit and e2e tests in a Playwright container against the running app (start it first).
set -e
cd "$(dirname "$0")/../frontend"
docker run --rm -v "$(pwd):/app" -v /app/node_modules -w /app \
  -e BASE_URL=http://host.docker.internal:8000 --add-host=host.docker.internal:host-gateway \
  mcr.microsoft.com/playwright:v1.58.0-noble \
  sh -c "npm ci && npm run test:unit && npm run test:e2e"
