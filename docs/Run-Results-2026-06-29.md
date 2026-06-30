# Run Results (June 29, 2026)

This document records the latest real execution results for the local stack.

## Command

```bash
REQUIRE_MODELS=1 scripts/run_e2e_live.sh
```

## Verified Output

- `E2E_OK`
- `files_indexed=79`
- `symbols_indexed=191`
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

## Notes

- Model routing selected a completion-capable model for code tasks.
- Chat streaming completed successfully with an SSE `done` event and no SSE `error` events.
