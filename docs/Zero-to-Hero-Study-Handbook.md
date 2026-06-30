# Zero to Hero Study Handbook: Local AI Software Engineer

This handbook is produced from static analysis of the repository files in `.` (no code execution in this run).

## Module 1: Foundations & Architecture

### 1.1 What this project does

`local-ai-software-engineer` is a local-first AI software engineering platform with:

- A FastAPI backend (`apps/api`) exposing repository indexing, search, architecture analysis, chat streaming, git operations, terminal execution, review/docs/test generation, memory, model routing, and observability APIs.
- A React + Vite frontend (`apps/web`) that calls those APIs through a single-page app.
- A Redis-backed worker (`apps/worker`) for background queue processing.
- PostgreSQL persistence for repository intelligence and audit/history data.

Primary use cases implemented in code:

- Register a local repository path, index files/symbols, and query code context.
- Generate architecture/dependency outputs and Mermaid diagrams from indexed content.
- Run streaming chat grounded with memory and attachments.
- Review code changes (repository review and PR diff review).
- Execute terminal commands with approval gating and audit logs.
- Inspect runtime/timeline observability data.

### 1.2 Core paradigms and patterns used

Definitions first, then where they appear:

- **Layered architecture**: separates API transport, service logic, and persistence.
Where in code: API routes in `apps/api/src/local_ai_se/api/routes/*`; services in `apps/api/src/local_ai_se/*/service.py` and `apps/api/src/local_ai_se/services/chat.py`; ORM models in `apps/api/src/local_ai_se/db/models.py`.
- **Asynchronous I/O**: non-blocking endpoints and service calls for DB/network/process operations.
Where in code: async routes plus `AsyncSession`, `httpx.AsyncClient`, and `asyncio.create_subprocess_*`.
- **Pipeline-style repository indexing**: deterministic file walk -> filtering -> metadata extraction -> persistence.
Where in code: `RepositoryIndexer.index_repository()` in `repository/indexer.py`.
- **Event streaming (SSE)**: token-by-token chat response delivery.
Where in code: `/chat/stream` route returning `EventSourceResponse`.
- **Graph-based orchestration**: agent flow represented as explicit state graph.
Where in code: LangGraph `StateGraph` in `agents/supervisor.py`.
- **Policy-based command safety**: command classifier determines approval requirements before execution.
Where in code: `CommandPolicy.classify()` in `terminal/policy.py`.
- **Config-driven runtime routing**: model routing behavior comes from YAML profiles/capability hints.
Where in code: `ModelRouter` + `model_router/models.yaml`.

### 1.3 Architecture description and interactions

Main component interactions from code:

- Frontend calls backend at `VITE_API_BASE_URL` (default in `src/lib/api.ts` is `http://localhost:8000/api/v1`; chat page fallback uses `http://localhost:18000/api/v1`).
- Backend authenticates via JWT (`core/security.py`, `api/deps.py`).
- Repository indexing writes file and symbol data to PostgreSQL (`repo_files`, `symbols`).
- Search/architecture/review/docs/tests read from indexed repository data.
- Chat route uses model router + Ollama `/api/chat` streaming.
- Terminal route enforces command policy then persists command audit data.
- Observability exposes host metrics and execution timeline from DB.
- Worker listens to Redis queues (`default`, `indexing`, `analysis`).

ASCII main flow:

```text
[React SPA: apps/web]
        |
        | HTTP (Bearer JWT)
        v
[FastAPI: apps/api/src/local_ai_se/main.py]
        |
        +--> [Auth + Security] -> JWT issue/verify
        |
        +--> [RepositoryIndexer] -> [PostgreSQL: repositories/repo_files/symbols/...]
        |
        +--> [SearchService / Architecture routes] -> query indexed tables
        |
        +--> [ChatService] -> [ModelRouter] -> [Ollama /api/chat]
        |
        +--> [TerminalService] -> [CommandPolicy] -> subprocess + terminal_commands audit
        |
        +--> [GitService] -> local git subprocess
        |
        +--> [Observability] -> /proc + nvidia-smi + DB timeline

[RQ Worker: apps/worker] <-> [Redis]
```

## Module 2: Repository Map

| File/Directory Path | Primary Responsibility | Key Classes/Functions | Important Configs/Variables |
| --- | --- | --- | --- |
| `apps/api/src/local_ai_se/main.py` | FastAPI app construction, CORS, lifespan logging | `app`, `lifespan()` | `settings.api_v1_prefix`, `settings.cors_origins` |
| `apps/api/src/local_ai_se/api/router.py` | Mounts all API route groups | `api_router` includes `health/auth/models/...` | Route prefixes like `/auth`, `/repos`, `/chat` |
| `apps/api/src/local_ai_se/core/config.py` | Environment-backed settings | `Settings` | `LSE_*` keys (`database_url`, `redis_url`, `ollama_base_url`, timeouts, JWT) |
| `apps/api/src/local_ai_se/core/security.py` | Password hashing and JWT handling | `hash_password()`, `verify_password()`, `create_access_token()`, `decode_access_token()` | `jwt_secret_key`, `jwt_algorithm`, `jwt_access_expire_minutes` |
| `apps/api/src/local_ai_se/api/deps.py` | Auth dependency for protected routes | `get_current_user()` | Bearer token + DB user lookup |
| `apps/api/src/local_ai_se/db/models.py` | SQLAlchemy domain model definitions | `User`, `Repository`, `RepoFile`, `Symbol`, `ChatSession`, `ChatMessage`, `AgentRun`, `AgentStep`, `TerminalSession`, `TerminalCommand`, `ReviewFinding`, `MemoryItem` | table names, FK relations, indexes |
| `apps/api/src/local_ai_se/db/session.py` | Async engine/session factory | `engine`, `SessionLocal`, `get_db_session()` | `settings.database_url`, pool settings |
| `apps/api/src/local_ai_se/db/migrations/versions/20260628_0001_initial.py` | Initial DB schema migration | `upgrade()`, `downgrade()` | Revision `20260628_0001` |
| `apps/api/src/local_ai_se/repository/indexer.py` | Repository scan/index pipeline | `RepositoryIndexer.index_repository()`, `_extract_python_symbols()` | `LANGUAGE_MAP`, `FRAMEWORK_MARKERS`, `max_file_bytes` |
| `apps/api/src/local_ai_se/search/service.py` | Keyword/semantic/symbol/hybrid search scoring | `SearchService.search()` | `SearchMode` literal |
| `apps/api/src/local_ai_se/services/chat.py` | Chat session handling and SSE token source | `ChatService.create_or_get_session()`, `stream_response()` | Ollama URL built from routed `base_url` |
| `apps/api/src/local_ai_se/model_router/service.py` | Model discovery and task routing | `ModelRouter.discover_models()`, `route()` | `models.yaml`, fallback base URLs, GPU memory cap |
| `apps/api/src/local_ai_se/model_router/models.yaml` | Routing profile/capability hints | N/A (data file) | `profiles`, `capability_hints`, `fallback_base_urls` |
| `apps/api/src/local_ai_se/agents/supervisor.py` | LangGraph supervisor workflow | `SupervisorGraph`, `planner_node()`, `repository_node()`, `code_node()`, `review_node()` | Agent state keys (`objective`, `plan`, `findings`, `done`) |
| `apps/api/src/local_ai_se/terminal/policy.py` | Command safety classification | `CommandPolicy.classify()` | `READ_ONLY_PREFIXES`, `MUTATING_TOKENS`, `NETWORK_TOKENS` |
| `apps/api/src/local_ai_se/terminal/service.py` | Terminal command execution + persistence | `TerminalService.execute()` | `timeout_seconds`, approval flow |
| `apps/api/src/local_ai_se/gitops/service.py` | Git subprocess adapter | `status()`, `diff()`, `history()`, `clone()`, `create_branch()`, `commit()`... | `.git` path check |
| `apps/api/src/local_ai_se/review/service.py` | Repository-level heuristic review | `ReviewService.review_repository()` | Rules for `eval(` and large-file `TODO` |
| `apps/api/src/local_ai_se/docsgen/service.py` | Documentation generation to repository | `DocumentationService.build_repository_docs()`, `write_docs()` | outputs `ARCHITECTURE.md`, `ONBOARDING.md` |
| `apps/api/src/local_ai_se/testing/service.py` | Test artifact generation | `TestGenerationService.generate_smoke_tests()` | writes `tests/test_repo_smoke_generated.py` |
| `apps/api/src/local_ai_se/observability/service.py` | Runtime metrics collection | `MetricsService.collect()` | `/proc/loadavg`, `/proc/meminfo`, optional `nvidia-smi` |
| `apps/api/src/local_ai_se/memory/service.py` | Memory CRUD/context fetch | `upsert_fact()`, `list_items()`, `clear_scope()`, `get_context()` | memory `scope` (`conversation`/`repository`) |
| `apps/api/src/local_ai_se/api/routes/*.py` | HTTP API endpoints per capability | route funcs like `stream_chat()`, `index_repository()`, `execute_command()` | request/response schemas and status behavior |
| `apps/web/src/app/App.tsx` | Frontend route tree | `App()` | paths (`/chat`, `/repos`, `/search`, `/architecture`, etc.) |
| `apps/web/src/lib/api.ts` | Shared Axios client + token attachment | `api`, `setAccessToken()` | `VITE_API_BASE_URL` |
| `apps/web/src/pages/*.tsx` | Feature pages and API calls | `RepositoryPage`, `SearchPage`, `ChatPage`, `TerminalPage`, etc. | page-local state keys (repo id, query, task type, token) |
| `apps/web/src/components/Layout.tsx` | App shell, nav, notifications, shortcuts | `Layout()` | keyboard shortcuts `Ctrl+K`, `Ctrl+Shift+C` |
| `apps/worker/src/local_ai_worker/main.py` | RQ worker process | `run_worker()` | `LISTEN_QUEUES`, `REDIS_URL` |
| `infra/docker-compose.yml` | Multi-service local deployment | N/A | services `postgres`, `redis`, `api`, `web`, `worker`; ports `18000`, `15173` |
| `Makefile` | Common dev commands | `setup`, `lint`, `test`, `api`, `web`, `compose-up` | command recipes |
| `scripts/dev-up.sh` | Local backend boot sequence | shell script | starts DB/Redis, runs migrations, launches API |
| `scripts/run_e2e_live.sh` | Full API capability validation script | shell script assertions | `API_BASE`, `WEB_BASE`, `REQUIRE_MODELS`, repo/test variables |

## Module 3: Core Execution Flows

### Flow A: Authentication and protected API access

1. `POST /api/v1/auth/bootstrap` (`api/routes/auth.py`) validates `LoginRequest`.
2. If user does not exist, it hashes password with Argon2 (`hash_password()`), inserts `User`, and returns `TokenResponse`.
3. Protected routes use `get_current_user()` (`api/deps.py`), which reads bearer token, decodes JWT (`decode_access_token()`), fetches user by email (`sub` claim), and rejects missing/invalid/inactive users with HTTP 401.

Input shape (`LoginRequest`):

```json
{
  "email": "user@example.com",
  "password": "minimum-8-characters"
}
```

Output shape (`TokenResponse`):

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

### Flow B: Repository discovery and indexing

Entrypoints:

- `POST /api/v1/repos`
- `POST /api/v1/repos/{repository_id}/index`

Step-by-step:

1. `create_repository()` resolves `payload.path` to absolute path and validates existence.
2. Creates a `Repository` row (or returns existing by unique path).
3. `index_repository()` fetches repo, then calls `RepositoryIndexer.index_repository()`.
4. Indexer clears prior `Symbol` and `RepoFile` rows for that repo.
5. Walks filesystem with `root.rglob("*")`, honoring `.gitignore` via `PathSpec`.
6. Skips `.git/*`, oversized files (`max_file_bytes`, default `300000`), and non-UTF-8 text.
7. Stores each file in `repo_files` with checksum and optional language.
8. For Python files, parses AST and stores class/function symbols in `symbols`.
9. Updates `Repository.language_summary`, `framework_summary`, `package_manager`.

Key code fragment (symbol extraction):

```python
if isinstance(node, ast.ClassDef):
    output.append({"symbol_type": "class", "name": node.name, ...})
elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
    output.append({"symbol_type": "function", "name": node.name, ...})
```

Index response (`IndexResponse`):

```json
{
  "repository_id": "<uuid>",
  "files_indexed": "<int>",
  "symbols_indexed": "<int>"
}
```

### Flow C: Code search

Entrypoint: `POST /api/v1/search`

- Route validates `SearchQuery` then calls `SearchService.search()`.
- Mode behavior in `search/service.py`:
`keyword` does path/content match with keyword-oriented score; `semantic` uses token-frequency proxy score from content occurrences; `symbol` joins `symbols` with `repo_files` and returns symbol preview; `hybrid` combines keyword and semantic scores.
- Results are score-sorted, deduplicated by file path, then truncated to `limit`.

Input shape:

```json
{
  "repository_id": "<uuid>",
  "query": "ModelRouter",
  "mode": "hybrid",
  "limit": 30
}
```

Output shape (`list[SearchResult]`):

```json
[
  {
    "path": "src/local_ai_se/model_router/service.py",
    "language": "python",
    "score": "<float>",
    "preview": "from __future__ import annotations ..."
  }
]
```

### Flow D: Architecture analysis and dependency graph generation

Entrypoints in `api/routes/architecture.py`:

- `GET /architecture/{repository_id}/summary`
- `GET /architecture/{repository_id}/dependency-graph`
- `GET /architecture/{repository_id}/mermaid`

Summary flow:

1. Loads repository and indexed files/symbols.
2. Returns language/framework summaries + module/symbol counts.
3. Derives `service_modules` where path contains `/service` or ends with `service.py`.

Dependency graph flow:

1. Scans indexed Python file contents.
2. Uses regex `^(?:from|import)\s+([a-zA-Z0-9_\.]+)`.
3. Emits edge list with `{ "from": <file path>, "to": <import target> }`.

Mermaid flow:

1. Creates `graph TD` text.
2. Adds edges `repo -> file` (up to 80 files).
3. Adds edges `file -> symbol` (up to 120 symbols).

Dependency graph output shape:

```json
{
  "repository": "local-ai-software-engineer",
  "node_count": "<int>",
  "edge_count": "<int>",
  "edges": [
    { "from": "src/local_ai_se/main.py", "to": "fastapi" }
  ]
}
```

### Flow E: Chat streaming and model routing

Entrypoint: `POST /api/v1/chat/stream`

Step-by-step:

1. `stream_chat()` builds `ChatService(router=get_model_router(), memory_service=MemoryService())`.
2. `create_or_get_session()` returns existing `ChatSession` if `session_id` exists; otherwise it routes task via `ModelRouter.route(task_type)` and creates a new `ChatSession(model=<routed model>)`.
3. `stream_response()` pulls memory context (`get_context(limit=5)`), appends attachment text (first 6000 chars each), stores user message in `chat_messages`, routes model again, then calls Ollama `POST {base_url}/api/chat` with `stream: true`.
4. Route converts tokens to SSE `event: token` payloads.
5. Emits SSE `event: done` with `session_id` and model.
6. On error, emits SSE `event: error` with detail.

Chat input (`ChatTurn`):

```json
{
  "session_id": null,
  "message": "Explain repository indexer",
  "repository_id": "<optional-uuid>",
  "task_type": "code",
  "attachments": [
    { "name": "snippet.py", "content": "def x(): pass" }
  ]
}
```

SSE events emitted by route:

```text
event: token
data: {"token":"..."}

event: done
data: {"session_id":"<uuid>","model":"<ollama-model>"}
```

### Flow F: Terminal execution with safety policy

Entrypoint: `POST /api/v1/terminal/execute`

1. Route clamps timeout to `settings.command_max_timeout_seconds`.
2. `TerminalService.execute()` classifies command via `CommandPolicy.classify()`.
3. Policy requires approval for compound/privileged syntax (`>`, `|`, `&&`, `;`, `sudo`), network commands (`curl`, `wget`, `git clone`, etc.), mutating commands (`rm`, `uv`, `npm`, etc.), and unknown commands.
4. If approval required and `approved=false`, command is persisted but not executed.
5. Otherwise executes subprocess in requested `cwd`, captures `stdout`/`stderr`, stores return code.
6. Timeout yields return code `124` with `stderr="command timed out"`.

Request shape (`TerminalCommandRequest`):

```json
{
  "session_id": null,
  "cwd": "/home/ahmad/AI",
  "command": "ls -la",
  "timeout_seconds": 300,
  "approved": false
}
```

Response shape (`TerminalCommandResponse`):

```json
{
  "command_id": "<uuid>",
  "requires_approval": false,
  "approved": true,
  "return_code": 0,
  "stdout": "...",
  "stderr": ""
}
```

### Flow G: Git integration

Entrypoints: `POST /api/v1/git/*` in `api/routes/git.py`.

- Supported operations include `clone`, `status`, `diff`, `history`, `branches`, `branch`, `checkout`, `commit`, `merge`, `rebase`, `stash`, `stash/pop`, `restore`, `blame`, `tags`, `tag`.
- `GitService.run()` validates repository by checking `.git` exists (except clone), then shells out to `git` with explicit args.
- Non-zero git exit codes raise `RuntimeError` with stderr text.

### Flow H: Review/docs/tests generation workflows

Repository review (`POST /reviews/{repository_id}`):

- Loads `repository.files` and scans content.
- Writes `ReviewFinding` rows for heuristic issues.
- Current implemented heuristics:
High severity if `eval(` is found; low severity for large files (`len(content) > 2000`) containing `TODO`.

PR review (`POST /pull-requests/review`):

- Inputs: `title`, `diff`.
- Computes added/removed lines from diff markers.
- Scans risky patterns: `eval(`, `subprocess`, `password`, `TODO`.
- Returns `summary`, `findings`, `suggestions`.

Docs generation (`POST /docs/{repository_id}`):

- Builds and writes two files to target repository root:
`ARCHITECTURE.md` and `ONBOARDING.md`.

Test generation (`POST /tests/{repository_id}/generate`):

- Writes `tests/test_repo_smoke_generated.py` containing a simple repository non-empty assertion.

### Flow I: Agent supervisor workflow

Entrypoint: `POST /api/v1/agents/run`

1. Creates `AgentRun(status="running", current_agent="supervisor")`.
2. Builds `SupervisorGraph` (LangGraph state graph).
3. Executes nodes in fixed order: `planner` -> `repository` -> `code` -> `review` -> `END`.
4. Persists each plan entry as `AgentStep(status="done")`.
5. Marks run completed.

Agent run output shape:

```json
{
  "run_id": "<uuid>",
  "result": {
    "objective": "...",
    "repository_path": "...",
    "plan": ["Objective: ...", "Analyze repository structure", "..."],
    "findings": ["Repository scope: ...", "Code agent prepared edit/test suggestions", "..."],
    "done": true
  }
}
```

### Flow J: Memory and observability

Memory API:

- `GET /memory?scope=...` returns list of `{id, scope, key, value, score}`.
- `POST /memory/clear` with `{ "scope": "conversation" }` deletes that scope.
- Chat uses `MemoryService.get_context()` and `upsert_fact()` to ground/save context.

Observability API:

- `GET /observability/runtime` returns runtime metrics:
`cpu_load_1m`, `memory_total_kb`, `memory_available_kb`, `gpu_snapshot`.
- `GET /observability/timeline` returns recent agent and terminal audit records:
`agent_steps[]` with `agent`, `step`, `status`, `created_at`; `terminal_commands[]` with `command`, `return_code`, `approved`, `created_at`.

## Module 4: Setup & Run Guide

### 4.1 Tech stack inferred from manifests

- Backend: Python, FastAPI, SQLAlchemy, Alembic (`apps/api/pyproject.toml`)
- Frontend: React 19 + Vite + TypeScript (`apps/web/package.json`)
- Worker: RQ + Redis (`apps/worker/pyproject.toml`)
- Database: PostgreSQL (`infra/docker-compose.yml`, Alembic migration)
- Model runtime: Ollama HTTP API (`model_router/service.py`, `services/chat.py`)

### 4.2 Prerequisites for a clean machine

- Python `>=3.13,<3.14` (declared in `pyproject.toml` and app manifests)
- `uv`
- Node.js + npm (frontend build/dev)
- Docker + Docker Compose (for `postgres`, `redis`, or full stack)
- Ollama service running for `/models` and `/chat/stream`

### 4.3 Environment configuration

Create env file from template:

```bash
cp .env.example .env
```

Required/important `.env` keys from `.env.example` and `core/config.py`:

- `LSE_ENVIRONMENT`
- `LSE_API_V1_PREFIX`
- `LSE_DATABASE_URL`
- `LSE_REDIS_URL`
- `LSE_JWT_SECRET_KEY`
- `LSE_OLLAMA_BASE_URL`
- `LSE_OLLAMA_TIMEOUT_SECONDS`
- `LSE_COMMAND_DEFAULT_TIMEOUT_SECONDS`
- `LSE_COMMAND_MAX_TIMEOUT_SECONDS`

Additional runtime keys supported by `Settings`:

- `LSE_CORS_ORIGINS` (list parsing via pydantic settings)
- `LSE_JWT_ALGORITHM`
- `LSE_JWT_ACCESS_EXPIRE_MINUTES`
- `LSE_MODELS_CONFIG_PATH`
- `LSE_ENABLE_GPU_METRICS`

Frontend env key used in code:

- `VITE_API_BASE_URL` (`apps/web/src/lib/api.ts`)

Worker env key:

- `REDIS_URL` (`apps/worker/src/local_ai_worker/main.py`)

### 4.4 Dependency install and local development commands

Install dependencies:

```bash
uv sync
cd apps/web && npm install
```

Run local backend path (from `scripts/dev-up.sh` logic):

```bash
docker compose -f infra/docker-compose.yml up -d postgres redis
uv sync
uv run --package local-ai-se-api alembic -c apps/api/alembic.ini upgrade head
uv run --package local-ai-se-api uvicorn local_ai_se.main:app --host 0.0.0.0 --port 8000
```

Run frontend dev server:

```bash
cd apps/web
npm run dev -- --host
```

Equivalent Makefile shortcuts:

- `make setup`
- `make lint`
- `make test`
- `make api`
- `make web`
- `make compose-up`

### 4.5 Full containerized startup

```bash
docker compose -f infra/docker-compose.yml up -d --build
```

Services and ports (compose file):

- API: `18000:8000`
- Web: `15173:80`
- Postgres and Redis internal service hosts: `postgres`, `redis`

### 4.6 Database migration and first-user bootstrap

Migration step:

```bash
uv run --package local-ai-se-api alembic -c apps/api/alembic.ini upgrade head
```

First admin bootstrap (acts as initial seeding step for auth):

```bash
curl -X POST http://localhost:8000/api/v1/auth/bootstrap \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"StrongPass123"}'
```

If already bootstrapped, use `/auth/login`.

### 4.7 Typical command sequence for first end-to-end usage

1. Bootstrap/login to obtain JWT.
2. `POST /repos` with local absolute path.
3. `POST /repos/{id}/index`.
4. Use `/search`, `/architecture/*`, `/chat/stream`.
5. Use `/reviews/{id}`, `/docs/{id}`, `/tests/{id}/generate` for automation workflows.

## Module 5: Study Plan & Practice Exercises

### 5.1 Ordered study plan for new learners

1. Read project shell and deployment files: `pyproject.toml`, `Makefile`, `infra/docker-compose.yml`.
2. Read backend entry and wiring: `main.py`, `api/router.py`, `core/config.py`, `api/deps.py`.
3. Read persistence model: `db/models.py`, migration `20260628_0001_initial.py`, `db/session.py`.
4. Read repository intelligence path: `api/routes/repository.py`, `repository/indexer.py`, `search/service.py`, `api/routes/architecture.py`.
5. Read chat and model routing path: `api/routes/chat.py`, `services/chat.py`, `model_router/service.py`, `model_router/models.yaml`, `memory/service.py`.
6. Read safe execution and git path: `terminal/policy.py`, `terminal/service.py`, `api/routes/terminal.py`, `gitops/service.py`, `api/routes/git.py`.
7. Read automation features: `review/service.py`, `docsgen/service.py`, `testing/service.py`, `api/routes/pull_requests.py`, `api/routes/agents.py`.
8. Read frontend integration: `apps/web/src/app/App.tsx`, `src/lib/api.ts`, `src/pages/*.tsx`, `src/components/Layout.tsx`.
9. Read tests to understand intended behavior boundaries: `apps/api/tests/unit/*`, `apps/api/tests/integration/test_health.py`.

### 5.2 Practical exercises with solution outlines

1. Exercise: Trace how a repository path becomes searchable data.
Task: Starting from `POST /repos`, identify every function that runs until `symbols` are stored.
Solution outline: `create_repository()` creates/returns `Repository`; `index_repository()` calls `RepositoryIndexer.index_repository()`; indexer reads files, creates `RepoFile`, extracts Python AST symbols via `_extract_python_symbols()`, writes `Symbol` rows, commits.

2. Exercise: Explain why `mode="semantic"` in search is not vector-embedding semantic search.
Task: Inspect scoring logic and provide evidence.
Solution outline: `search/service.py` computes `semantic_score` as `content_l.count(lowered_query) / 8.0`, so it is frequency-based lexical scoring, not embeddings.

3. Exercise: Document the approval decision for commands `rg foo src`, `uv sync`, and `curl http://x`.
Task: Use policy rules to classify each command and reason.
Solution outline: `rg foo src` is read-only allowlist (`requires_approval=False`); `uv sync` hits `MUTATING_TOKENS` (`True`); `curl ...` hits `NETWORK_TOKENS` (`True`).

4. Exercise: Describe how model routing adapts to machine capability.
Task: Explain `max_size` derivation and eligibility rules.
Solution outline: `route()` starts with profile max size, adjusts with `_gpu_memory_gb()` (or clamps to `4.0` if unknown), then ranks discovered models by capability score and size penalty; eligibility requires `embedding` for embedding tasks, completion+vision/ocr for OCR, completion otherwise.

5. Exercise: Decode the SSE contract for chat.
Task: List emitted events and their payload keys.
Solution outline: `api/routes/chat.py` emits `token` events (`{"token": ...}`), `done` (`{"session_id": ..., "model": ...}`), and `error` (`{"detail": ...}`) on exceptions.

6. Exercise: Identify exactly what the architecture dependency graph endpoint returns.
Task: Provide the top-level keys and edge shape.
Solution outline: `/architecture/{id}/dependency-graph` returns `repository`, `node_count`, `edge_count`, `edges`; each edge is `{ "from": <python file path>, "to": <import module string> }`.

7. Exercise: Compare repository review and PR review implementations.
Task: Explain what each one scans and stores/returns.
Solution outline: repository review scans indexed file contents and persists `ReviewFinding` rows; PR review scans raw diff text from request body and returns computed findings/suggestions without DB persistence.

8. Exercise: Map frontend pages to backend endpoints.
Task: Pick 5 pages and list endpoint calls.
Solution outline: `RepositoryPage` -> `/repos`, `/repos/{id}/index`; `SearchPage` -> `/search`; `ChatPage` -> `/chat/stream`; `TerminalPage` -> `/terminal/execute`; `ModelManagerPage` -> `/models`, `/models/route/{task_type}`.

9. Exercise: Explain how observability timeline data is built.
Task: Identify which tables are queried and returned fields.
Solution outline: `api/routes/observability.py` queries `AgentStep` and `TerminalCommand` ordered by `created_at desc`, then returns selected fields for each list.

10. Exercise: Verify where generated docs/tests are written.
Task: Identify exact file names and target directories.
Solution outline: docs generation writes `ARCHITECTURE.md` and `ONBOARDING.md` to repository root (`docsgen/service.py`); test generation writes `tests/test_repo_smoke_generated.py` (`testing/service.py`).

## Learner Verification Checklist

Use this checklist to self-assess understanding:

- I can explain how `get_current_user()` enforces JWT-protected access and failure modes.
- I can describe the full repository indexing pipeline from path registration to `RepoFile`/`Symbol` persistence.
- I can distinguish `keyword`, `semantic`, `symbol`, and `hybrid` search behavior in code.
- I can explain how architecture summary, dependency graph, and Mermaid outputs are generated from indexed tables.
- I can describe chat streaming internals, including memory context, model routing, and SSE event contract.
- I can explain why some terminal commands are blocked pending approval and where command audit logs are stored.
- I can trace one git endpoint from HTTP payload to `git` subprocess invocation.
- I can explain the difference between repository review and PR review workflows.
- I can list the required environment/config keys and startup sequence (dependencies, migrations, bootstrap).
- I can map major frontend pages to their backend endpoints and expected response shapes.
