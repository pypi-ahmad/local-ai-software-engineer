from __future__ import annotations

import ast
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import UUID

from pathspec import PathSpec
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.core.logging import logger
from local_ai_se.db.models import RepoFile, Repository, Symbol

LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".jsx": "javascript",
    ".go": "go",
    ".rs": "rust",
    ".java": "java",
    ".kt": "kotlin",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".toml": "toml",
    ".json": "json",
    ".md": "markdown",
}

FRAMEWORK_MARKERS = {
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "react": "React",
    "next": "Next.js",
    "langgraph": "LangGraph",
}


@dataclass(slots=True)
class IndexStats:
    files_indexed: int
    symbols_indexed: int


class RepositoryIndexer:
    def __init__(self, max_file_bytes: int = 300_000) -> None:
        self.max_file_bytes = max_file_bytes

    async def index_repository(self, session: AsyncSession, repository: Repository) -> IndexStats:
        root = Path(repository.path).expanduser().resolve()
        if not root.exists() or not root.is_dir():
            raise FileNotFoundError(f"Repository path not found: {root}")

        await session.execute(delete(Symbol).where(Symbol.repository_id == repository.id))
        await session.execute(delete(RepoFile).where(RepoFile.repository_id == repository.id))
        await session.flush()

        ignore_spec = self._load_gitignore(root)
        file_count = 0
        symbol_count = 0
        language_summary: dict[str, int] = {}
        discovered_frameworks: set[str] = set()
        package_manager: str | None = self._detect_package_manager(root)

        for file_path in root.rglob("*"):
            if not file_path.is_file():
                continue
            relative = file_path.relative_to(root).as_posix()
            if relative.startswith(".git/"):
                continue
            if ignore_spec and ignore_spec.match_file(relative):
                continue
            if file_path.stat().st_size > self.max_file_bytes:
                continue

            try:
                content = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue

            checksum = hashlib.sha256(content.encode("utf-8")).hexdigest()
            language = LANGUAGE_MAP.get(file_path.suffix.lower())
            if language:
                language_summary[language] = language_summary.get(language, 0) + 1
            for marker, framework in FRAMEWORK_MARKERS.items():
                if marker in content.lower()[:4000]:
                    discovered_frameworks.add(framework)

            db_file = RepoFile(
                repository_id=repository.id,
                path=relative,
                language=language,
                checksum_sha256=checksum,
                content=content,
            )
            session.add(db_file)
            await session.flush()
            file_count += 1

            if language == "python":
                symbols = self._extract_python_symbols(content)
                for sym in symbols:
                    session.add(
                        Symbol(
                            repository_id=repository.id,
                            file_id=db_file.id,
                            symbol_type=sym["symbol_type"],
                            name=sym["name"],
                            line_start=sym["line_start"],
                            line_end=sym["line_end"],
                        )
                    )
                symbol_count += len(symbols)

        repository.language_summary = language_summary
        repository.framework_summary = sorted(discovered_frameworks)
        repository.package_manager = package_manager
        await session.commit()
        logger.info(
            "repository_indexed",
            repo_id=str(repository.id),
            files=file_count,
            symbols=symbol_count,
        )
        return IndexStats(files_indexed=file_count, symbols_indexed=symbol_count)

    @staticmethod
    def _load_gitignore(root: Path) -> PathSpec[Any] | None:
        gitignore = root / ".gitignore"
        if not gitignore.exists():
            return None
        patterns = gitignore.read_text(encoding="utf-8").splitlines()
        return PathSpec.from_lines("gitwildmatch", patterns)

    @staticmethod
    def _detect_package_manager(root: Path) -> str | None:
        markers = {
            "pnpm-lock.yaml": "pnpm",
            "yarn.lock": "yarn",
            "package-lock.json": "npm",
            "uv.lock": "uv",
            "poetry.lock": "poetry",
            "requirements.txt": "pip",
        }
        for marker, manager in markers.items():
            if (root / marker).exists():
                return manager
        return None

    @staticmethod
    def _extract_python_symbols(content: str) -> list[dict[str, int | str]]:
        output: list[dict[str, int | str]] = []
        try:
            tree = ast.parse(content)
        except SyntaxError:
            return output

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                output.append(
                    {
                        "symbol_type": "class",
                        "name": node.name,
                        "line_start": node.lineno,
                        "line_end": getattr(node, "end_lineno", node.lineno),
                    }
                )
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                output.append(
                    {
                        "symbol_type": "function",
                        "name": node.name,
                        "line_start": node.lineno,
                        "line_end": getattr(node, "end_lineno", node.lineno),
                    }
                )
        return output


async def get_repository_by_id(session: AsyncSession, repository_id: UUID) -> Repository:
    result = await session.execute(select(Repository).where(Repository.id == repository_id))
    repository = result.scalar_one_or_none()
    if repository is None:
        raise ValueError("Repository not found")
    return repository
