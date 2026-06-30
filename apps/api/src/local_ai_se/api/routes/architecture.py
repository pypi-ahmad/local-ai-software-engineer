from __future__ import annotations

import re
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import RepoFile, Repository, Symbol, User
from local_ai_se.db.session import get_db_session

router = APIRouter()


@router.get("/{repository_id}/mermaid")
async def architecture_mermaid(
    repository_id: UUID,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    repo = (await session.execute(select(Repository).where(Repository.id == repository_id))).scalar_one_or_none()
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")

    files = list((await session.execute(select(RepoFile).where(RepoFile.repository_id == repository_id))).scalars())
    symbols = list((await session.execute(select(Symbol).where(Symbol.repository_id == repository_id))).scalars())

    lines = ["graph TD"]
    for file_row in files[:80]:
        file_id = file_row.path.replace("/", "_").replace(".", "_")
        lines.append(f'  repo["{repo.name}"] --> {file_id}["{file_row.path}"]')
    for symbol in symbols[:120]:
        file_node = next((f for f in files if f.id == symbol.file_id), None)
        if file_node is None:
            continue
        file_id = file_node.path.replace("/", "_").replace(".", "_")
        symbol_id = f"sym_{symbol.name}_{symbol.line_start}".replace("-", "_")
        lines.append(f'  {file_id} --> {symbol_id}["{symbol.symbol_type}:{symbol.name}"]')
    return {"mermaid": "\n".join(lines)}


@router.get("/{repository_id}/dependency-graph")
async def dependency_graph(
    repository_id: UUID,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    repo = (await session.execute(select(Repository).where(Repository.id == repository_id))).scalar_one_or_none()
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    files = list((await session.execute(select(RepoFile).where(RepoFile.repository_id == repository_id))).scalars())

    edges: list[dict[str, str]] = []
    import_pattern = re.compile(r"^(?:from|import)\s+([a-zA-Z0-9_\\.]+)", re.MULTILINE)
    for file_row in files:
        if file_row.language != "python":
            continue
        for match in import_pattern.findall(file_row.content):
            edges.append({"from": file_row.path, "to": match})

    return {
        "repository": repo.name,
        "node_count": len(files),
        "edge_count": len(edges),
        "edges": edges[:500],
    }


@router.get("/{repository_id}/summary")
async def architecture_summary(
    repository_id: UUID,
    _: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> dict[str, object]:
    repo = (await session.execute(select(Repository).where(Repository.id == repository_id))).scalar_one_or_none()
    if repo is None:
        raise HTTPException(status_code=404, detail="Repository not found")

    files = (
        await session.execute(select(RepoFile).where(RepoFile.repository_id == repository_id))
    ).scalars().all()
    symbols = (
        await session.execute(select(Symbol).where(Symbol.repository_id == repository_id))
    ).scalars().all()
    service_modules = [item.path for item in files if "/service" in item.path or item.path.endswith("service.py")]

    return {
        "repository": repo.name,
        "language_summary": repo.language_summary,
        "framework_summary": repo.framework_summary,
        "module_count": len(files),
        "symbol_count": len(symbols),
        "service_modules": service_modules[:100],
    }
