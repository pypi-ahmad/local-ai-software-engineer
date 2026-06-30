from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.db.models import Repository, ReviewFinding


@dataclass(slots=True)
class ReviewIssue:
    severity: str
    title: str
    detail: str
    file_path: str | None
    line_number: int | None


class ReviewService:
    async def review_repository(self, session: AsyncSession, repository: Repository) -> list[ReviewIssue]:
        files = repository.files
        issues: list[ReviewIssue] = []

        for file_row in files:
            content = file_row.content
            if "eval(" in content:
                issues.append(
                    ReviewIssue(
                        severity="high",
                        title="Unsafe eval usage",
                        detail="Avoid eval on dynamic inputs; use explicit parsing or dispatch maps.",
                        file_path=file_row.path,
                        line_number=self._line_for_token(content, "eval("),
                    )
                )
            if "TODO" in content and len(content) > 2000:
                issues.append(
                    ReviewIssue(
                        severity="low",
                        title="Large file with unresolved TODOs",
                        detail="Break file and close TODOs before scaling feature surface.",
                        file_path=file_row.path,
                        line_number=self._line_for_token(content, "TODO"),
                    )
                )

        for issue in issues:
            session.add(
                ReviewFinding(
                    repository_id=repository.id,
                    severity=issue.severity,
                    title=issue.title,
                    detail=issue.detail,
                    file_path=issue.file_path,
                    line_number=issue.line_number,
                )
            )
        await session.commit()
        return issues

    @staticmethod
    def _line_for_token(content: str, token: str) -> int | None:
        if token not in content:
            return None
        return content[: content.index(token)].count("\n") + 1
