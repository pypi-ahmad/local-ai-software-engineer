from __future__ import annotations

from typing import cast

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import User
from local_ai_se.db.session import get_db_session
from local_ai_se.schemas.search import SearchQuery, SearchResult
from local_ai_se.search.service import SearchMode, SearchService

router = APIRouter()
service = SearchService()


@router.post("", response_model=list[SearchResult])
async def search(
    payload: SearchQuery,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[SearchResult]:
    rows = await service.search(
        session=session,
        repository_id=payload.repository_id,
        query=payload.query,
        mode=cast(SearchMode, payload.mode),
        limit=payload.limit,
    )
    return [SearchResult.model_validate(row) for row in rows]
