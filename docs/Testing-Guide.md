# Testing Guide

## Test Types

- Unit tests: policy, router, indexer behavior.
- Integration tests: API + DB paths (SQLite fallback for CI speed).
- UI smoke checks via `npm run build`.

## Run Commands

```bash
uv run pytest
uv run ruff check .
uv run mypy apps/api/src
cd apps/web && npm run build
```

## Generated Tests

Endpoint `/tests/{repository_id}/generate` writes deterministic smoke test artifact into target repo.

## Latest Verified Run

See `docs/Run-Results-2026-06-29.md` for the latest strict E2E results (`REQUIRE_MODELS=1`).
