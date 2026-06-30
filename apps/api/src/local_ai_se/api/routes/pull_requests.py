from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import User

router = APIRouter()


class PullRequestReviewRequest(BaseModel):
    title: str = Field(min_length=1)
    diff: str = Field(min_length=1)


@router.post("/review")
async def review_pull_request(
    payload: PullRequestReviewRequest,
    _: User = Depends(get_current_user),
) -> dict[str, object]:
    lines_added = sum(1 for line in payload.diff.splitlines() if line.startswith("+") and not line.startswith("+++"))
    lines_removed = sum(1 for line in payload.diff.splitlines() if line.startswith("-") and not line.startswith("---"))

    risky_patterns = {
        "eval(": "Potential code injection risk",
        "subprocess": "Command execution requires strict input validation",
        "password": "Sensitive data handling review required",
        "TODO": "Incomplete logic marker in change set",
    }

    findings: list[dict[str, str]] = []
    lowered = payload.diff.lower()
    for pattern, detail in risky_patterns.items():
        if pattern.lower() in lowered:
            findings.append(
                {
                    "severity": "high" if pattern in {"eval(", "subprocess"} else "medium",
                    "title": f"Risky pattern detected: {pattern}",
                    "detail": detail,
                }
            )

    summary = (
        f"PR '{payload.title}' changes +{lines_added}/-{lines_removed} lines. "
        f"Risk findings: {len(findings)}."
    )
    suggestions = [
        "Add regression tests for modified code paths.",
        "Run security lint and static analysis before merge.",
        "Confirm documentation/changelog updates for behavior changes.",
    ]

    return {
        "summary": summary,
        "findings": findings,
        "suggestions": suggestions,
    }
