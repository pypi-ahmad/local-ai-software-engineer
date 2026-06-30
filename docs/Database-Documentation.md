# Database Documentation

## Engine

- PostgreSQL primary store.
- Alembic migrations in `apps/api/src/local_ai_se/db/migrations`.

## Core Tables

- `users`: local auth.
- `repositories`: repo metadata and summaries.
- `repo_files`: indexed content and checksums.
- `symbols`: extracted symbol graph nodes.
- `chat_sessions`, `chat_messages`: conversation history.
- `agent_runs`, `agent_steps`: orchestration timeline.
- `terminal_sessions`, `terminal_commands`: execution audit log.
- `review_findings`: static review output.
- `memory_items`: long-term memory entries.

## Why These Tables Exist

- Keep agent decisions and side-effects auditable.
- Support graph-aware search and architecture generation.
- Persist contextual memory for better autonomous behavior.
