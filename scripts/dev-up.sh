#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose -f infra/docker-compose.yml up -d postgres redis
uv sync
uv run --package local-ai-se-api alembic -c apps/api/alembic.ini upgrade head
uv run --package local-ai-se-api uvicorn local_ai_se.main:app --host 0.0.0.0 --port 8000
