
import json

from src.repository_doctor.agents.context_manager import (
    build_context_chunks,
)


def test_context_chunks_are_valid_json():

    state = {
        "repository": "test/project",
        "repository_summary": {},
        "static_findings": [],
        "code_structure": {
            "files": [
                {
                    "file": "analysis.ipynb",
                    "language": "jupyter",
                    "status": "success",
                    "functions": [],
                    "classes": [],
                    "imports": [],
                    "code_cell_sources": [
                        {
                            "cell_number": 1,
                            "source": "import pandas as pd",
                        }
                    ],
                    "documentation": [
                        {
                            "cell_number": 2,
                            "content": "# Data analysis",
                        }
                    ],
                    "output_metadata": [],
                }
            ]
        },
    }

    chunks = build_context_chunks(
        state,
        "Architecture Agent",
    )

    assert len(chunks) >= 1

    for chunk in chunks:
        parsed = json.loads(chunk)
        assert "context_units" in parsed


def test_large_notebook_is_split_into_chunks():

    state = {
        "repository": "test/large-notebook",
        "repository_summary": {},
        "static_findings": [],
        "code_structure": {
            "files": [
                {
                    "file": "large.ipynb",
                    "language": "jupyter",
                    "status": "success",
                    "functions": [],
                    "classes": [],
                    "imports": [],
                    "code_cell_sources": [
                        {
                            "cell_number": index,
                            "source": (
                                f"# Cell {index}\n"
                                + "x = 123456789\n" * 80
                            ),
                        }
                        for index in range(1, 15)
                    ],
                    "documentation": [],
                    "output_metadata": [],
                }
            ]
        },
    }

    chunks = build_context_chunks(
        state,
        "Architecture Agent",
        max_chars=5000,
    )

    assert len(chunks) > 1

    for chunk in chunks:
        assert len(chunk) <= 5000
        json.loads(chunk)


def test_security_context_filters_static_findings():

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
        "code_structure": {
            "files": [],
        },
    }

    chunks = build_context_chunks(
        state,
        "Security Agent",
    )

    parsed = json.loads(chunks[0])

    findings = parsed["static_findings"]

    assert len(findings) == 1
    assert findings[0]["title"] == "Unsafe eval"
