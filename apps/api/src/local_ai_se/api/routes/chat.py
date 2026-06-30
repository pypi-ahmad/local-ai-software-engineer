from __future__ import annotations

from collections.abc import AsyncGenerator

import orjson
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette import EventSourceResponse

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import User
from local_ai_se.db.session import get_db_session
from local_ai_se.memory.service import MemoryService
from local_ai_se.model_router.service import get_model_router
from local_ai_se.schemas.chat import ChatTurn
from local_ai_se.services.chat import ChatService

router = APIRouter()


@router.post("/stream")
async def stream_chat(
    payload: ChatTurn,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> EventSourceResponse:
    service = ChatService(router=get_model_router(), memory_service=MemoryService())
    try:
        chat_session = await service.create_or_get_session(session, payload.session_id, payload.task_type)
    except Exception as exc:
        detail = str(exc) or exc.__class__.__name__
        raise HTTPException(status_code=503, detail=f"Chat initialization failed: {detail}") from exc

    async def generator() -> AsyncGenerator[dict[str, str]]:
        try:
            async for token in service.stream_response(
                db_session=session,
                chat_session=chat_session,
                user_message=payload.message,
                task_type=payload.task_type,
                repository_id=payload.repository_id,
                attachments=[attachment.model_dump() for attachment in payload.attachments],
            ):
                yield {"event": "token", "data": orjson.dumps({"token": token}).decode("utf-8")}
            yield {
                "event": "done",
                "data": orjson.dumps({"session_id": str(chat_session.id), "model": chat_session.model}).decode(
                    "utf-8"
                ),
            }
        except Exception as exc:
            detail = str(exc) or exc.__class__.__name__
            yield {
                "event": "error",
                "data": orjson.dumps({"detail": f"Chat stream failed: {detail}"}).decode("utf-8"),
            }

    return EventSourceResponse(generator())
