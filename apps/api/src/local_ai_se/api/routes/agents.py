from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.agents.supervisor import SupervisorGraph
from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import AgentRun, AgentStep, User
from local_ai_se.db.session import get_db_session

router = APIRouter()


class AgentRunRequest(BaseModel):
    objective: str
    repository_path: str | None = None


@router.post("/run")
async def run_agents(
    payload: AgentRunRequest,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    run = AgentRun(objective=payload.objective, status="running", current_agent="supervisor")
    session.add(run)
    await session.flush()

    graph = SupervisorGraph()
    result = graph.run(payload.objective, payload.repository_path)

    for idx, step in enumerate(result.get("plan", []), start=1):
        session.add(
            AgentStep(
                run_id=run.id,
                agent_name="supervisor",
                step_name=f"step-{idx}",
                status="done",
                detail=step,
                duration_ms=10,
            )
        )
    run.status = "completed"
    run.current_agent = None
    await session.commit()
    return {"run_id": str(run.id), "result": result}
