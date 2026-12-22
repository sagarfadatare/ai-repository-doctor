
import json

from src.repository_doctor.agents.agent_nodes import build_context


def test_agent_context_includes_notebook_content():

    state = {
        "repository": "test/notebook-project",
        "repository_summary": {},
        "static_findings": [],
        "code_structure": {
            "total_repository_files": 2,
            "total_files_analyzed": 2,
            "notebook_files_detected": 1,
            "notebook_files_analyzed": 1,
            "total_notebook_code_cells": 2,
            "total_notebook_markdown_cells": 1,
            "language_counts": {
                "jupyter": 1
            },
            "files": [
                {
                    "file": "analysis.ipynb",
                    "language": "jupyter",
                    "status": "success",
                    "code_cells": 2,
                    "markdown_cells": 1,
                    "functions": [
                        {
                            "name": "train_model",
                            "cell_number": 2
                        }
                    ],
                    "classes": [],
                    "imports": [
                        {
                            "statement": "import pandas as pd",
                            "cell_number": 2
                        }
                    ],
                    "syntax_errors": [],
                    "code_cell_sources": [
                        {
                            "cell_number": 2,
                            "source": "import pandas as pd"
                        }
                    ],
                    "documentation": [
                        {
                            "cell_number": 1,
                            "content": "# Model Training"
                        }
                    ],
                    "output_metadata": [],
                }
            ],
            "dependency_graph": {},
            "documentation": {},
            "configuration": {},
        },
    }

    context = build_context(
        state,
        "Architecture Agent",
    )

    parsed = json.loads(context)

    notebook = parsed["file_analyses"][0]

    assert notebook["language"] == "jupyter"
    assert notebook["code_cells"] == 2
    assert notebook["notebook_code"][0]["cell_number"] == 2
    assert "import pandas as pd" in (
        notebook["notebook_code"][0]["source"]
    )
    assert notebook["notebook_documentation"][0][
        "content"
    ] == "# Model Training"


def test_security_agent_receives_security_findings_only():

    state = {
        "static_findings": [
            {
                "category": "security",
                "title": "Unsafe eval",
            },
            {
                "category": "code_quality",
                "title": "Unused import",
            },
        ],
        "code_structure": {},
    }

    context = build_context(
        state,
        "Security Agent",
    )

    parsed = json.loads(context)

    assert len(parsed["static_findings"]) == 1
    assert parsed["static_findings"][0]["title"] == "Unsafe eval"
