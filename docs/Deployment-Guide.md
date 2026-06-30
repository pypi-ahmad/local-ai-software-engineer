# Deployment Guide

## Local Production-Style Deployment

```bash
docker compose -f infra/docker-compose.yml up -d --build
```

Services:

- `postgres`
- `redis`
- `api`
- `web`

## Environment Hardening

- Set strong `LSE_JWT_SECRET_KEY`.
- Restrict CORS origins.
- Use non-default DB credentials.
- Bind services to trusted interfaces only.
