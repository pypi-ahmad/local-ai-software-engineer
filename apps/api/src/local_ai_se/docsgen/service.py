from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from local_ai_se.db.models import Repository


@dataclass(slots=True)
class GeneratedDocument:
    name: str
    content: str


class DocumentationService:
    def build_repository_docs(self, repository: Repository) -> list[GeneratedDocument]:
        arch = self._architecture_doc(repository)
        onboarding = self._onboarding_doc(repository)
        return [
            GeneratedDocument(name="ARCHITECTURE.md", content=arch),
            GeneratedDocument(name="ONBOARDING.md", content=onboarding),
        ]

    def write_docs(self, repository: Repository, docs: list[GeneratedDocument]) -> list[str]:
        root = Path(repository.path)
        written: list[str] = []
        for doc in docs:
            path = root / doc.name
            path.write_text(doc.content, encoding="utf-8")
            written.append(path.as_posix())
        return written

    @staticmethod
    def _architecture_doc(repository: Repository) -> str:
        langs = ", ".join(f"{k}:{v}" for k, v in repository.language_summary.items()) or "unknown"
        frameworks = ", ".join(repository.framework_summary) or "none"
        return (
            f"# Architecture Overview\n\n"
            f"## Repository\n- Name: {repository.name}\n- Path: {repository.path}\n"
            f"\n## Language Distribution\n- {langs}\n"
            f"\n## Frameworks\n- {frameworks}\n"
        )

    @staticmethod
    def _onboarding_doc(repository: Repository) -> str:
        return (
            "# Onboarding Guide\n\n"
            f"1. Clone or open `{repository.path}`.\n"
            "2. Review architecture and dependency graph.\n"
            "3. Run tests and baseline quality checks before edits.\n"
        )
