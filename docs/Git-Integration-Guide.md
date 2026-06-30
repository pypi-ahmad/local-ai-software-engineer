# Git Integration Guide

## Supported Operations

- Status, diff, history endpoints.
- Repository path validation (`.git` required).
- Local git-first workflow.

## Security

- Commands run on explicit repository path.
- No implicit remote pushes.
- Errors propagated directly for operator visibility.

## Extension Path

- Add branch/create/merge/rebase endpoints.
- Add optional GitHub token integration for PR metadata.
