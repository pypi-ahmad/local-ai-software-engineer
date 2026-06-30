from __future__ import annotations

from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import Repository, User
from local_ai_se.db.session import get_db_session
from local_ai_se.repository.indexer import RepositoryIndexer, get_repository_by_id
from local_ai_se.schemas.repository import IndexResponse, RepositoryCreateRequest, RepositoryProfile

router = APIRouter()
indexer = RepositoryIndexer()


@router.post("", response_model=RepositoryProfile)
async def create_repository(
    payload: RepositoryCreateRequest,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> RepositoryProfile:
    resolved_path = Path(payload.path).expanduser().resolve()
    if not resolved_path.exists():
        raise HTTPException(status_code=400, detail=f"Repository path not found: {resolved_path}")

    existing = (
        await session.execute(select(Repository).where(Repository.path == resolved_path.as_posix()))
    ).scalar_one_or_none()
    if existing is not None:
        return RepositoryProfile.model_validate(existing, from_attributes=True)

    repository = Repository(name=payload.name, path=resolved_path.as_posix())
    session.add(repository)
    await session.commit()
    await session.refresh(repository)
    return RepositoryProfile.model_validate(repository, from_attributes=True)


@router.get("", response_model=list[RepositoryProfile])
async def list_repositories(
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> list[RepositoryProfile]:
    repositories = list((await session.execute(select(Repository).order_by(Repository.updated_at.desc()))).scalars())
    return [RepositoryProfile.model_validate(item, from_attributes=True) for item in repositories]


@router.post("/{repository_id}/index", response_model=IndexResponse)
async def index_repository(
    repository_id: UUID,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> IndexResponse:
    try:
        repository = await get_repository_by_id(session, repository_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    stats = await indexer.index_repository(session, repository)
    return IndexResponse(
        repository_id=repository.id,
        files_indexed=stats.files_indexed,
        symbols_indexed=stats.symbols_indexed,
    )
