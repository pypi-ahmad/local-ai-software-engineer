from __future__ import annotations

from fastapi import APIRouter

from local_ai_se.api.routes import (
    agents,
    architecture,
    auth,
    chat,
    docs,
    git,
    health,
    memory,
    models,
    observability,
    pull_requests,
    repository,
    review,
    search,
    terminal,
    testing,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(models.router, prefix="/models", tags=["models"])
api_router.include_router(repository.router, prefix="/repos", tags=["repos"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(git.router, prefix="/git", tags=["git"])
api_router.include_router(terminal.router, prefix="/terminal", tags=["terminal"])
api_router.include_router(review.router, prefix="/reviews", tags=["reviews"])
api_router.include_router(pull_requests.router, prefix="/pull-requests", tags=["pull-requests"])
api_router.include_router(docs.router, prefix="/docs", tags=["docs"])
api_router.include_router(testing.router, prefix="/tests", tags=["tests"])
api_router.include_router(memory.router, prefix="/memory", tags=["memory"])
api_router.include_router(architecture.router, prefix="/architecture", tags=["architecture"])
api_router.include_router(observability.router, prefix="/observability", tags=["observability"])
