# Installation Guide

## Prerequisites

- Linux host with Python 3.13.13 available.
- `uv` installed.
- Docker + Docker Compose.
- Ollama installed and running (`ollama serve`).
- Optional NVIDIA GPU + CUDA.

## Setup Steps

1. Copy env file:
   - `cp .env.example .env`
2. Sync Python dependencies:
   - `uv sync`
3. Start infra services:
   - `docker compose -f infra/docker-compose.yml up -d postgres redis`
4. Apply DB migrations:
   - `uv run --package local-ai-se-api alembic -c apps/api/alembic.ini upgrade head`
5. Start backend API:
   - `uv run --package local-ai-se-api uvicorn local_ai_se.main:app --host 0.0.0.0 --port 8000`
6. Start frontend:
   - `cd apps/web && npm install && npm run dev -- --host`

## First Login

- Bootstrap admin:
  - `POST /api/v1/auth/bootstrap`
  - Body: `{"email":"you@example.com","password":"strong-password"}`
