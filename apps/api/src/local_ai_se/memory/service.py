from __future__ import annotations

from uuid import UUID

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.db.models import MemoryItem


class MemoryService:
    async def upsert_fact(
        self,
        session: AsyncSession,
        scope: str,
        key: str,
        value: str,
        score: float,
    ) -> None:
        existing = (
            await session.execute(
                select(MemoryItem).where(MemoryItem.scope == scope, MemoryItem.key == key)
            )
        ).scalar_one_or_none()
        if existing is None:
            session.add(MemoryItem(scope=scope, key=key, value=value, score=score))
        else:
            existing.value = value
            existing.score = score
        await session.flush()

    async def list_items(self, session: AsyncSession, scope: str | None = None) -> list[MemoryItem]:
        stmt = select(MemoryItem).order_by(desc(MemoryItem.score), desc(MemoryItem.updated_at)).limit(200)
        if scope:
            stmt = stmt.where(MemoryItem.scope == scope)
        return list((await session.execute(stmt)).scalars().all())

    async def clear_scope(self, session: AsyncSession, scope: str) -> int:
        items = await self.list_items(session, scope)
        for item in items:
            await session.delete(item)
        await session.commit()
        return len(items)

    async def get_context(
        self,
        session: AsyncSession,
        repository_id: UUID | None,
        limit: int,
    ) -> list[MemoryItem]:
        scope = "repository" if repository_id else "conversation"
        stmt = (
            select(MemoryItem)
            .where(MemoryItem.scope == scope)
            .order_by(desc(MemoryItem.score), desc(MemoryItem.updated_at))
            .limit(limit)
        )
        return list((await session.execute(stmt)).scalars().all())
