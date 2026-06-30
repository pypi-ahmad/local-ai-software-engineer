from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class TerminalCommandRequest(BaseModel):
    session_id: UUID | None = None
    cwd: str = Field(min_length=1)
    command: str = Field(min_length=1)
    timeout_seconds: int = Field(default=120, ge=1, le=3600)
    approved: bool = False


class TerminalCommandResponse(BaseModel):
    command_id: str
    requires_approval: bool
    approved: bool | None
    return_code: int | None
    stdout: str
    stderr: str
