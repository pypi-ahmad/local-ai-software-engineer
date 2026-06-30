.PHONY: setup lint test api web compose-up

setup:
	uv sync
	cd apps/web && npm install

lint:
	uv run ruff check .
	uv run mypy apps/api/src

format:
	uv run ruff format .

test:
	uv run pytest

api:
	uv run --package local-ai-se-api uvicorn local_ai_se.main:app --host 0.0.0.0 --port 8000

web:
	cd apps/web && npm run dev -- --host

compose-up:
	docker compose -f infra/docker-compose.yml up -d --build
