# Ollama Setup Guide

## Verify Service

```bash
ollama serve
ollama list
```

## Recommended Local Models (8 GB VRAM aware)

- Code/chat: `qwen3.5:4b`, `granite4.1:3b`, `phi4-mini:3.8b`
- Embeddings: `qwen3-embedding:4b`
- OCR: `glm-ocr`
- Translation: `translategemma:4b`

## Routing

Model selection is dynamic and configurable through:

- `apps/api/src/local_ai_se/model_router/models.yaml`
