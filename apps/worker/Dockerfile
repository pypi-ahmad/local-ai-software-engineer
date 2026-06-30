FROM python:3.13-slim

WORKDIR /app
COPY apps/worker /app/apps/worker

RUN pip install --no-cache-dir uv && \
    UV_CACHE_DIR=/tmp/uv uv pip install --system /app/apps/worker

WORKDIR /app/apps/worker
ENV PYTHONPATH=/app/apps/worker/src
CMD ["python", "-m", "local_ai_worker.main"]
