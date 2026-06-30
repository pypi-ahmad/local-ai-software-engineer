# API Documentation

Base URL: `/api/v1`

## Auth

- `POST /auth/bootstrap`: create first admin account.
- `POST /auth/login`: issue JWT access token.

## Models

- `GET /models`: discover local Ollama models.
- `GET /models/route/{task_type}`: route task to best model.

## Repository

- `POST /repos`: register repository path.
- `GET /repos`: list repositories.
- `POST /repos/{id}/index`: index files/symbols/metadata.

## Search

- `POST /search`: keyword/semantic/hybrid/symbol queries.

## Chat

- `POST /chat/stream`: SSE token streaming responses.

## Agents

- `POST /agents/run`: execute supervisor flow.

## Git

- `POST /git/status`
- `POST /git/diff`
- `POST /git/history`

## Terminal

- `POST /terminal/execute`: command execution with policy gate.

## Review / Docs / Tests

- `POST /reviews/{repository_id}`
- `POST /docs/{repository_id}`
- `POST /tests/{repository_id}/generate`

## Memory

- `GET /memory`
- `POST /memory/clear`

## Architecture / Observability

- `GET /architecture/{repository_id}/mermaid`
- `GET /observability/runtime`
