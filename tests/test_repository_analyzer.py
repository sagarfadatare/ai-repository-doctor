
from pathlib import Path

from src.repository_doctor.parsers.repository_analyzer import (
    analyze_repository_structure,
)


def test_repository_analyzer(tmp_path: Path):

    source = tmp_path / "main.py"

    source.write_text(
        """
import pandas as pd

class DataProcessor:
    def process(self, data):
        return data

def main():
    return DataProcessor()
""",
        encoding="utf-8"
    )

    readme = tmp_path / "README.md"
    readme.write_text(
        "# Test Repository\nA sample Python project.",
        encoding="utf-8"
    )

    files = [
        {"path": "main.py", "size": source.stat().st_size},
        {"path": "README.md", "size": readme.stat().st_size},
    ]

    result = analyze_repository_structure(
        repository_path=str(tmp_path),
        files=files,
    )

    assert result["python_files_analyzed"] == 1
    assert result["total_functions"] == 2
    assert result["total_classes"] == 1
    assert result["total_imports"] == 1
    assert "readme.md" in result["documentation"]
    assert "main.py" in result["dependency_graph"]


def test_repository_analyzer_empty_repository(tmp_path: Path):

    result = analyze_repository_structure(
        repository_path=str(tmp_path),
        files=[],
    )

    assert result["python_files_analyzed"] == 0
    assert result["total_functions"] == 0
    assert result["total_classes"] == 0
    assert result["total_imports"] == 0
