from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import User
from local_ai_se.db.session import get_db_session
from local_ai_se.memory.service import MemoryService

router = APIRouter()
service = MemoryService()


class ClearPayload(BaseModel):
    scope: str


@router.get("")
async def list_memory(
    scope: str | None = None,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    items = await service.list_items(session, scope)
    return {
        "items": [
            {"id": str(item.id), "scope": item.scope, "key": item.key, "value": item.value, "score": item.score}
            for item in items
        ]
    }


@router.post("/clear")
async def clear_memory(
    payload: ClearPayload,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, int]:
    deleted = await service.clear_scope(session, payload.scope)
    return {"deleted": deleted}
