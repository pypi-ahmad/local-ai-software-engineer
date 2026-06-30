# Troubleshooting Guide

## API Cannot Start

- Verify DB URL and Postgres service.
- Run migration command again.

## Model Discovery Fails

- Ensure `ollama serve` active.
- Verify `LSE_OLLAMA_BASE_URL`.

## Terminal Commands Always Require Approval

- Command likely outside read-only allowlist.
- Set `approved=true` only after review.

## Frontend Cannot Reach API

- Confirm backend running on `:8000`.
- Check token storage and CORS origin config.
