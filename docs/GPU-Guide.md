# GPU Guide

## Detection

Runtime metrics endpoint attempts `nvidia-smi` query. If unavailable, system continues in CPU mode.

## 8 GB VRAM Optimization

- Prefer 3B-4B models for concurrent workloads.
- Keep one embedding model resident for indexing and memory.
- Route high-latency jobs (OCR/review) sequentially under heavy load.

## Validation

- Check `/api/v1/observability/runtime` for GPU snapshot.
- Check `ollama ps` for active model processor split.
