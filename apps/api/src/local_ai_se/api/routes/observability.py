from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import AgentStep, TerminalCommand, User
from local_ai_se.db.session import get_db_session
from local_ai_se.observability.service import MetricsService

router = APIRouter()
service = MetricsService()


@router.get("/runtime")
async def runtime_metrics(_: User = Depends(get_current_user)) -> dict[str, object]:
    metrics = await service.collect()
    return asdict(metrics)


@router.get("/timeline")
async def execution_timeline(
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    steps = list((await session.execute(select(AgentStep).order_by(AgentStep.created_at.desc()).limit(100))).scalars())
    commands = list(
        (await session.execute(select(TerminalCommand).order_by(TerminalCommand.created_at.desc()).limit(100))).scalars()
    )
    return {
        "agent_steps": [
            {
                "agent": row.agent_name,
                "step": row.step_name,
                "status": row.status,
                "created_at": row.created_at.isoformat(),
            }
            for row in steps
        ],
        "terminal_commands": [
            {
                "command": row.command,
                "return_code": row.return_code,
                "approved": row.approved,
                "created_at": row.created_at.isoformat(),
            }
            for row in commands
        ],
    }
