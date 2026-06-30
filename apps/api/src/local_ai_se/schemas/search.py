from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class SearchQuery(BaseModel):
    repository_id: UUID
    query: str = Field(min_length=1)
    mode: str = Field(default="hybrid", pattern="^(keyword|semantic|hybrid|symbol)$")
    limit: int = Field(default=20, ge=1, le=200)


class SearchResult(BaseModel):
    path: str
    language: str | None
    score: float
    preview: str
