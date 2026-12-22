
import nbformat

from src.repository_doctor.parsers.notebook_parser import (
    analyze_notebook,
)


def create_test_notebook(path):
    notebook = nbformat.v4.new_notebook()

    notebook.cells = [
        nbformat.v4.new_markdown_cell(
            "# Machine Learning Project\n"
            "This notebook trains a model."
        ),
        nbformat.v4.new_code_cell(
            "import pandas as pd\n"
            "import numpy as np\n"
            "\n"
            "def load_data():\n"
            "    return pd.DataFrame()\n"
        ),
        nbformat.v4.new_code_cell(
            "class ModelTrainer:\n"
            "    def train(self):\n"
            "        return True\n"
        ),
    ]

    nbformat.write(notebook, path)


def test_notebook_analysis(tmp_path):
    notebook_path = tmp_path / "model.ipynb"

    create_test_notebook(notebook_path)

    result = analyze_notebook(str(notebook_path))

    assert result["status"] == "success"
    assert result["language"] == "jupyter"

    assert result["code_cells"] == 2
    assert result["markdown_cells"] == 1

    assert len(result["functions"]) == 2
    assert len(result["classes"]) == 1
    assert len(result["imports"]) == 2

    assert result["functions"][0]["cell_number"] == 2
    assert result["classes"][0]["cell_number"] == 3

    assert len(result["documentation"]) == 1


def test_empty_notebook(tmp_path):
    notebook_path = tmp_path / "empty.ipynb"

    notebook = nbformat.v4.new_notebook()
    nbformat.write(notebook, notebook_path)

    result = analyze_notebook(str(notebook_path))

    assert result["status"] == "success"
    assert result["code_cells"] == 0
    assert result["markdown_cells"] == 0
    assert result["functions"] == []
    assert result["classes"] == []


def test_invalid_notebook(tmp_path):
    notebook_path = tmp_path / "invalid.ipynb"
    notebook_path.write_text(
        "This is not a valid notebook",
        encoding="utf-8",
    )

    result = analyze_notebook(str(notebook_path))

    assert result["status"] == "failed"
    assert "error" in result
