from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class RepositoryCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    path: str = Field(min_length=1)


class RepositoryProfile(BaseModel):
    id: UUID
    name: str
    path: str
    default_branch: str
    language_summary: dict[str, int]
    framework_summary: list[str]
    package_manager: str | None


class IndexResponse(BaseModel):
    repository_id: UUID
    files_indexed: int
    symbols_indexed: int
