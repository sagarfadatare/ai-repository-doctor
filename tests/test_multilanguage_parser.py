
from pathlib import Path

from src.repository_doctor.parsers.tree_sitter_parser import (
    analyze_source_file,
)


def test_javascript_parser(tmp_path: Path):
    file = tmp_path / "app.js"

    file.write_text(
        """
import React from 'react';

function greet(name) {
    return `Hello ${name}`;
}

class UserService {
    getUser() {
        return null;
    }
}
""",
        encoding="utf-8",
    )

    result = analyze_source_file(str(file))

    assert result["status"] == "success"
    assert result["language"] == "javascript"
    assert len(result["functions"]) >= 1
    assert len(result["classes"]) >= 1
    assert len(result["imports"]) >= 1


def test_html_parser(tmp_path: Path):
    file = tmp_path / "index.html"

    file.write_text(
        """
<!DOCTYPE html>
<html>
<body>
    <h1>Hello World</h1>
    <form><input type="text"></form>
</body>
</html>
""",
        encoding="utf-8",
    )

    result = analyze_source_file(str(file))

    assert result["status"] == "success"
    assert result["language"] == "html"


def test_css_parser(tmp_path: Path):
    file = tmp_path / "style.css"

    file.write_text(
        """
body {
    margin: 0;
}

.container {
    display: flex;
}
""",
        encoding="utf-8",
    )

    result = analyze_source_file(str(file))

    assert result["status"] == "success"
    assert result["language"] == "css"


def test_python_parser_still_works(tmp_path: Path):
    file = tmp_path / "main.py"

    file.write_text(
        """
import pandas as pd

def process_data():
    return pd.DataFrame()
""",
        encoding="utf-8",
    )

    result = analyze_source_file(str(file))

    assert result["status"] == "success"
    assert result["language"] == "python"
    assert len(result["functions"]) == 1
    assert len(result["imports"]) == 1
