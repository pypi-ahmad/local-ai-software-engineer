# Local AI Software Engineer

Local-first AI software engineering platform (FastAPI + React + PostgreSQL + Redis + Ollama).

This document is based on a **real end-to-end execution** on **June 30, 2026** from this exact codebase.
No mock runs, no simulation data.

## 1) What You Get

- Repository registration + indexing (`repo_files`, `symbols`)
- Search API (`keyword`, `semantic`, `symbol`, `hybrid`)
- Architecture summary + dependency graph + Mermaid graph output
- Streaming chat via Ollama model routing
- Code review + PR review endpoints
- Documentation generation + test generation endpoints
- Git integration endpoints (status/diff/history/branches, etc.)
- Terminal execution with approval policy and audit trail
- Memory API (list/clear scoped memory)
- Observability runtime + timeline endpoints

## 2) Real Verified Run (June 30, 2026)

### Environment verified

- Python `3.14.4`
- uv `0.11.19`
- Node `v24.16.0`
- npm `11.13.0`

### Compile / dependency / build checks (real)

Commands executed:

```bash
UV_CACHE_DIR=/tmp/uv-cache uv sync --all-packages
cd apps/web && NPM_CONFIG_CACHE=/tmp/npm-cache npm ci && cd ../..
UV_CACHE_DIR=/tmp/uv-cache uv run ruff check .
UV_CACHE_DIR=/tmp/uv-cache uv run mypy apps/api/src
UV_CACHE_DIR=/tmp/uv-cache uv run pytest
cd apps/web && npm run build && cd ../..
```

Observed result:

- `uv sync`: success
- `npm ci`: success
- `ruff`: all checks passed
- `mypy`: success (no issues)
- `pytest`: `8 passed`
- frontend production build: success

### Live stack run (real)

```bash
docker compose -p lseprod -f infra/docker-compose.yml up -d --build
docker compose -p lseprod -f infra/docker-compose.yml exec -T api alembic -c alembic.ini upgrade head
```

Health:

```bash
curl http://127.0.0.1:18000/api/v1/health
# HTTP 200
```

### Full strict E2E execution (real)

```bash
API_BASE=http://127.0.0.1:18000/api/v1 \
WEB_BASE=http://127.0.0.1:15173 \
WORKDIR=/tmp/lse-prod-final-20260630-152239/e2e-live \
REPOSITORY_NAME=local-ai-se-final \
REPOSITORY_PATH=/app/apps/api \
REQUIRE_MODELS=1 \
scripts/run_e2e_live.sh
```

Observed output:

- `E2E_OK`
- `files_indexed=76`
- `symbols_indexed=190`
- `search_hits=3`
- `review_issues=3`
- `docs_written=2`
- `generated_tests=1`
- `terminal_readonly_return=0`
- `terminal_mutating_requires_approval=True`
- `MODELS_HTTP=200`
- `ROUTE_HTTP=200`
- `CHAT_HTTP=200`
- `CHAT_DONE_EVENTS=1`
- `CHAT_ERROR_EVENTS=0`

Evidence artifacts directory:

- `/tmp/lse-prod-final-20260630-152239/e2e-live`

## 3) Architecture and Code Logic

### High-level components

- `apps/api`: FastAPI app, route handlers, services, DB models, migrations
- `apps/web`: React + Vite SPA
- `apps/worker`: Redis-backed worker process
- `infra/docker-compose.yml`: local production-like deployment

### Core backend flow

1. Auth issues JWT via `/api/v1/auth/*`.
2. Repo path is registered (`/repos`) then indexed (`/repos/{id}/index`).
3. Indexer stores file content + symbol graph into DB.
4. Search/architecture/review/docs/tests endpoints read indexed data.
5. Chat endpoint routes task to Ollama-selected model and streams SSE.
6. Terminal endpoint enforces approval policy before command execution.
7. Observability exposes runtime metrics and execution timeline.

### Key modules

- Entry: `apps/api/src/local_ai_se/main.py`
- Router: `apps/api/src/local_ai_se/api/router.py`
- Indexer: `apps/api/src/local_ai_se/repository/indexer.py`
- Search: `apps/api/src/local_ai_se/search/service.py`
- Chat: `apps/api/src/local_ai_se/services/chat.py`
- Model router: `apps/api/src/local_ai_se/model_router/service.py`
- Terminal policy/service: `apps/api/src/local_ai_se/terminal/policy.py`, `.../service.py`
- Git service: `apps/api/src/local_ai_se/gitops/service.py`
- Observability: `apps/api/src/local_ai_se/observability/service.py`

### Persistence model (observed live)

Tables verified with non-zero usage in run:

- `repositories|1`
- `repo_files|76`
- `symbols|190`
- `chat_sessions|1`
- `chat_messages|2`
- `agent_runs|1`
- `agent_steps|6`
- `terminal_sessions|3`
- `terminal_commands|3`
- `review_findings|3`
- `memory_items|0` (cleared intentionally during verification)

## 4) Zero-to-Hero Setup

### Prerequisites

- Docker + Docker Compose
- `uv`
- Node.js + npm
- Ollama running locally

Optional:

```bash
nvidia-smi
```

### Clone + env

```bash
cd /home/ahmad/AI
git clone <repo-url> local-ai-software-engineer
cd local-ai-software-engineer
cp .env.example .env
```

### Install + quality + build

```bash
UV_CACHE_DIR=/tmp/uv-cache uv sync --all-packages
cd apps/web && NPM_CONFIG_CACHE=/tmp/npm-cache npm ci && cd ../..
UV_CACHE_DIR=/tmp/uv-cache uv run ruff check .
UV_CACHE_DIR=/tmp/uv-cache uv run mypy apps/api/src
UV_CACHE_DIR=/tmp/uv-cache uv run pytest
cd apps/web && npm run build && cd ../..
```

### Start stack + migrate

```bash
docker compose -p lseprod -f infra/docker-compose.yml up -d --build
docker compose -p lseprod -f infra/docker-compose.yml exec -T api alembic -c alembic.ini upgrade head
```

### Bootstrap user

```bash
curl -X POST http://127.0.0.1:18000/api/v1/auth/bootstrap \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"StrongPass123"}'
```

If user exists:

```bash
curl -X POST http://127.0.0.1:18000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"StrongPass123"}'
```

### Run strict E2E

```bash
API_BASE=http://127.0.0.1:18000/api/v1 \
WEB_BASE=http://127.0.0.1:15173 \
WORKDIR=/tmp/lse-e2e \
REPOSITORY_NAME=local-ai-se \
REPOSITORY_PATH=/app/apps/api \
REQUIRE_MODELS=1 \
scripts/run_e2e_live.sh
```

## 5) API Surface

Base: `/api/v1`

- `/health`
- `/auth/*`
- `/models/*`
- `/repos/*`
- `/search`
- `/chat/stream`
- `/agents/run`
- `/git/*`
- `/terminal/execute`
- `/reviews/*`
- `/pull-requests/*`
- `/docs/*`
- `/tests/*`
- `/memory/*`
- `/architecture/*`
- `/observability/*`

## 6) Production Notes from Real Run

- API runtime image includes `git`, required for Git endpoints.
- Web runtime uses Nginx SPA fallback (`try_files ... /index.html`) so direct routes like `/terminal` return `200`.
- E2E chat probe uses deterministic short prompt in `scripts/run_e2e_live.sh` to avoid timeout false negatives.

## 7) Troubleshooting

### npm install issue in restricted environments

Use explicit npm cache path:

```bash
cd apps/web
NPM_CONFIG_CACHE=/tmp/npm-cache npm ci
```

### Port conflict on `18000` or `15173`

Stop conflicting service, or run a compose override with alternate host ports.

### Model endpoints fail

Check Ollama availability and `LSE_OLLAMA_BASE_URL`.

## 8) Stop Services

```bash
docker compose -p lseprod -f infra/docker-compose.yml down
```

## 9) License

MIT

<p align="center">Made with ❤️ by Ahmad Mujtaba</p>
