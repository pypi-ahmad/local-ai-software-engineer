from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.core.config import settings
from local_ai_se.db.models import User
from local_ai_se.db.session import get_db_session
from local_ai_se.schemas.terminal import TerminalCommandRequest, TerminalCommandResponse
from local_ai_se.terminal.service import TerminalService

router = APIRouter()
service = TerminalService()


@router.post("/execute", response_model=TerminalCommandResponse)
async def execute_command(
    payload: TerminalCommandRequest,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> TerminalCommandResponse:
    timeout = min(payload.timeout_seconds, settings.command_max_timeout_seconds)
    row = await service.execute(
        session=session,
        cwd=payload.cwd,
        command=payload.command,
        timeout_seconds=timeout,
        approved=payload.approved,
        session_id=payload.session_id,
    )
    return TerminalCommandResponse(
        command_id=str(row.id),
        requires_approval=row.requires_approval,
        approved=row.approved,
        return_code=row.return_code,
        stdout=row.stdout,
        stderr=row.stderr,
    )
