from __future__ import annotations

from dataclasses import asdict
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import Repository, User
from local_ai_se.db.session import get_db_session
from local_ai_se.review.service import ReviewService

router = APIRouter()
service = ReviewService()


@router.post("/{repository_id}")
async def review_repository(
    repository_id: UUID,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    repo = (await session.execute(select(Repository).where(Repository.id == repository_id))).scalar_one_or_none()
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    await session.refresh(repo, ["files"])
    issues = await service.review_repository(session, repo)
    return {"repository_id": str(repository_id), "issues": [asdict(issue) for issue in issues]}
