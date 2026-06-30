# Repository Intelligence Guide

## What It Does

- Walks repository tree.
- Applies `.gitignore` rules.
- Detects language, frameworks, package manager.
- Extracts Python symbols (classes/functions).
- Builds indexed file + symbol catalog.

## Why It Exists

AI quality drops without grounded repository context. Indexing builds deterministic context source for chat, search, review, and generation.

## How It Works

1. Register repository with `/repos`.
2. Trigger `/repos/{id}/index`.
3. Indexer writes to `repo_files` and `symbols`.
4. Search and architecture routes query this catalog.

## Best Practices

- Re-index after large refactors.
- Keep `.gitignore` accurate to avoid noise.
- Limit binary/large files for faster runs.
