from pathlib import Path

from local_ai_se.repository.indexer import RepositoryIndexer


def test_extract_python_symbols() -> None:
    source = """
class Service:
    def run(self) -> None:
        pass

def helper() -> str:
    return "ok"
"""
    symbols = RepositoryIndexer()._extract_python_symbols(source)
    names = {item["name"] for item in symbols}
    assert "Service" in names
    assert "run" in names
    assert "helper" in names


def test_package_manager_detection(tmp_path: Path) -> None:
    (tmp_path / "uv.lock").write_text("", encoding="utf-8")
    manager = RepositoryIndexer._detect_package_manager(tmp_path)
    assert manager == "uv"
