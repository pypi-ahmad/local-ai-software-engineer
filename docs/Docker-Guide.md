# Docker Guide

## Files

- `apps/api/Dockerfile`
- `apps/web/Dockerfile`
- `infra/docker-compose.yml`

## Design Decisions

- Separate API and web images.
- External Ollama host via `host.docker.internal` in compose.
- Persistent Postgres volume.

## Recommended Improvements

- Multi-stage uv sync caching for faster builds.
- Non-root runtime users.
- Compose profiles for GPU-aware services.
