from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from local_ai_se.db.models import Repository


@dataclass(slots=True)
class GeneratedTestArtifact:
    path: str
    content: str


class TestGenerationService:
    def generate_smoke_tests(self, repository: Repository) -> list[GeneratedTestArtifact]:
        tests_dir = Path(repository.path) / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)
        artifact_path = tests_dir / "test_repo_smoke_generated.py"
        content = (
            "from pathlib import Path\n\n"
            "def test_repository_contains_files() -> None:\n"
            "    root = Path(__file__).resolve().parents[1]\n"
            "    assert any(root.iterdir())\n"
        )
        artifact_path.write_text(content, encoding="utf-8")
        return [GeneratedTestArtifact(path=artifact_path.as_posix(), content=content)]
