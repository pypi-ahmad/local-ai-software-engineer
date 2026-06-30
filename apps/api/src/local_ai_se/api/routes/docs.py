from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import Repository, User
from local_ai_se.db.session import get_db_session
from local_ai_se.docsgen.service import DocumentationService

router = APIRouter()
service = DocumentationService()


@router.post("/{repository_id}")
async def generate_docs(
    repository_id: UUID,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    repo = (await session.execute(select(Repository).where(Repository.id == repository_id))).scalar_one_or_none()
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    docs = service.build_repository_docs(repo)
    paths = service.write_docs(repo, docs)
    return {"repository_id": str(repository_id), "written": paths}
