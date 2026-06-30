# Architecture Guide

## Design Goals

- Privacy-first local execution.
- Deterministic, inspectable multi-agent runtime.
- Strong separation of concerns (API/domain/services/infrastructure).
- Scalable indexing/search for large repositories.

## Subsystems

- `apps/api`: API + domain services + orchestration.
- `apps/web`: IDE-style UI.
- `apps/worker`: background execution workers.
- `infra`: deployment manifests.

## Backend Layers

- API layer: FastAPI route handlers and transport validation.
- Application services: chat, search, index, review, docs/test generation.
- Domain model: repository, symbols, chats, agent runs, terminal audits.
- Infrastructure adapters: DB, Redis, Ollama, Git shell execution.

## Agent Orchestration

LangGraph state graph:

1. Planner Agent
2. Repository Agent
3. Code Agent
4. Review Agent

Execution returns plan + findings. Persisted in `agent_runs` + `agent_steps`.

## Tradeoffs

- Chosen: local-first REST + SPA simplicity.
- Avoided: full multi-tenant RBAC in v1 to keep hardened single-user path stable.
