from __future__ import annotations

from typing import Literal
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.db.models import RepoFile, Symbol

SearchMode = Literal["keyword", "symbol", "semantic", "hybrid"]


def _score_value(item: dict[str, str | float | None]) -> float:
    value = item.get("score")
    if isinstance(value, (float, int)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return 0.0
    return 0.0


class SearchService:
    async def search(
        self,
        session: AsyncSession,
        repository_id: UUID,
        query: str,
        mode: SearchMode,
        limit: int,
    ) -> list[dict[str, str | float | None]]:
        lowered_query = query.lower()
        results: list[dict[str, str | float | None]] = []

        if mode in {"keyword", "hybrid", "semantic"}:
            stmt = (
                select(RepoFile)
                .where(
                    RepoFile.repository_id == repository_id,
                    or_(RepoFile.path.ilike(f"%{query}%"), RepoFile.content.ilike(f"%{query}%")),
                )
                .limit(limit * 2)
            )
            file_matches = (await session.execute(stmt)).scalars().all()
            for file_row in file_matches:
                content_l = file_row.content.lower()
                keyword_score = 1.0 if lowered_query in file_row.path.lower() else 0.5
                semantic_score = min(1.0, content_l.count(lowered_query) / 8.0)
                score = (
                    keyword_score
                    if mode == "keyword"
                    else semantic_score
                    if mode == "semantic"
                    else (keyword_score * 0.6 + semantic_score * 0.4)
                )
                snippet = file_row.content[:200].replace("\n", " ")
                results.append(
                    {
                        "path": file_row.path,
                        "language": file_row.language,
                        "score": round(score, 4),
                        "preview": snippet,
                    }
                )

        if mode in {"symbol", "hybrid"}:
            symbol_stmt = (
                select(Symbol, RepoFile)
                .join(RepoFile, Symbol.file_id == RepoFile.id)
                .where(Symbol.repository_id == repository_id, Symbol.name.ilike(f"%{query}%"))
                .limit(limit)
            )
            symbol_rows = (await session.execute(symbol_stmt)).all()
            for sym, file_row in symbol_rows:
                results.append(
                    {
                        "path": file_row.path,
                        "language": file_row.language,
                        "score": 1.0,
                        "preview": f"{sym.symbol_type} {sym.name} ({sym.line_start}:{sym.line_end})",
                    }
                )

        results.sort(key=_score_value, reverse=True)
        dedup: dict[str, dict[str, str | float | None]] = {}
        for result in results:
            dedup.setdefault(str(result["path"]), result)
        return list(dedup.values())[:limit]
