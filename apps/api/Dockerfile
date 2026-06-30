FROM python:3.13-slim

WORKDIR /app
COPY apps/api /app/apps/api

RUN apt-get update && \
    apt-get install -y --no-install-recommends git && \
    rm -rf /var/lib/apt/lists/* && \
    pip install --no-cache-dir uv && \
    UV_CACHE_DIR=/tmp/uv uv pip install --system /app/apps/api

WORKDIR /app/apps/api
ENV PYTHONPATH=/app/apps/api/src
EXPOSE 8000
CMD ["uvicorn", "local_ai_se.main:app", "--host", "0.0.0.0", "--port", "8000"]
