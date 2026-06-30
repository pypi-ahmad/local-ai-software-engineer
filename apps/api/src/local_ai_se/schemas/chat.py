from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class Attachment(BaseModel):
    name: str
    content: str


class ChatTurn(BaseModel):
    session_id: UUID | None = None
    message: str = Field(min_length=1)
    repository_id: UUID | None = None
    task_type: str = Field(default="chat")
    attachments: list[Attachment] = Field(default_factory=list)


class Citation(BaseModel):
    source_type: str
    label: str
    path: str | None = None
