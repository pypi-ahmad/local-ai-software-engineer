from __future__ import annotations

import json
from collections.abc import AsyncIterator
from uuid import UUID

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.core.config import settings
from local_ai_se.db.models import ChatMessage, ChatSession
from local_ai_se.memory.service import MemoryService
from local_ai_se.model_router.service import ModelRouter


class ChatService:
    def __init__(self, router: ModelRouter, memory_service: MemoryService) -> None:
        self.router = router
        self.memory_service = memory_service

    async def create_or_get_session(
        self,
        db_session: AsyncSession,
        session_id: UUID | None,
        task_type: str,
    ) -> ChatSession:
        if session_id:
            existing = await db_session.get(ChatSession, session_id)
            if existing is not None:
                return existing

        route = await self.router.route(task_type)
        chat_session = ChatSession(title="New Session", model=route.model)
        db_session.add(chat_session)
        await db_session.flush()
        return chat_session

    async def stream_response(
        self,
        db_session: AsyncSession,
        chat_session: ChatSession,
        user_message: str,
        task_type: str,
        repository_id: UUID | None,
        attachments: list[dict[str, str]],
    ) -> AsyncIterator[str]:
        context_items = await self.memory_service.get_context(db_session, repository_id=repository_id, limit=5)
        context_blob = "\n".join(f"- {item.value}" for item in context_items)
        attachment_blob = "\n".join(
            f"Attachment {item['name']}:\n{item['content'][:6000]}" for item in attachments
        )
        prompt = user_message
        if context_blob:
            prompt = f"Context:\n{context_blob}\n\nUser:\n{prompt}"
        if attachment_blob:
            prompt = f"{prompt}\n\nAttached Files:\n{attachment_blob}"

        db_session.add(ChatMessage(session_id=chat_session.id, role="user", content=user_message))
        await db_session.flush()

        route = await self.router.route(task_type)
        url = f"{route.base_url.rstrip('/')}/api/chat"
        payload = {
            "model": route.model,
            "stream": True,
            "messages": [
                {"role": "system", "content": "You are a senior software engineering assistant."},
                {"role": "user", "content": prompt},
            ],
        }

        assistant_text_chunks: list[str] = []
        timeout = httpx.Timeout(settings.ollama_timeout_seconds, connect=5.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    parsed = json.loads(line)
                    token = parsed.get("message", {}).get("content", "")
                    if token:
                        assistant_text_chunks.append(token)
                        yield token
                    if parsed.get("done"):
                        break

        assistant_text = "".join(assistant_text_chunks)
        db_session.add(ChatMessage(session_id=chat_session.id, role="assistant", content=assistant_text))
        await self.memory_service.upsert_fact(
            db_session,
            scope="conversation",
            key=f"session:{chat_session.id}",
            value=user_message[:500],
            score=0.6,
        )
        await db_session.commit()
