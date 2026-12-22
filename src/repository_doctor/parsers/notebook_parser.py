
from pathlib import Path

import nbformat

from .python_parser import extract_python_structure


def analyze_notebook(file_path: str) -> dict:
    path = Path(file_path)

    result = {
        "file": str(path),
        "language": "jupyter",
        "status": "success",
        "code_cells": 0,
        "markdown_cells": 0,
        "functions": [],
        "classes": [],
        "imports": [],
        "syntax_errors": [],
        "documentation": [],
        "code_cell_sources": [],
        "output_metadata": [],
    }

    try:
        notebook = nbformat.read(
            str(path),
            as_version=4
        )

        # Validate notebook structure.
        nbformat.validate(notebook)

        for index, cell in enumerate(notebook.cells):
            cell_number = index + 1
            source = cell.source or ""

            if cell.cell_type == "markdown":
                result["markdown_cells"] += 1

                if source.strip():
                    result["documentation"].append({
                        "cell_index": index,
                        "cell_number": cell_number,
                        "content": source[:3000],
                    })

            elif cell.cell_type == "code":
                result["code_cells"] += 1

                if source.strip():
                    result["code_cell_sources"].append({
                        "cell_index": index,
                        "cell_number": cell_number,
                        "source": source[:5000],
                    })

                    analysis = extract_python_structure(source)

                    for item in analysis["functions"]:
                        item["cell_index"] = index
                        item["cell_number"] = cell_number

                    for item in analysis["classes"]:
                        item["cell_index"] = index
                        item["cell_number"] = cell_number

                    for item in analysis["imports"]:
                        item["cell_index"] = index
                        item["cell_number"] = cell_number

                    for item in analysis["syntax_errors"]:
                        item["cell_index"] = index
                        item["cell_number"] = cell_number

                    result["functions"].extend(
                        analysis["functions"]
                    )
                    result["classes"].extend(
                        analysis["classes"]
                    )
                    result["imports"].extend(
                        analysis["imports"]
                    )
                    result["syntax_errors"].extend(
                        analysis["syntax_errors"]
                    )

                # Keep output metadata, not potentially huge output content.
                outputs = cell.get("outputs", [])

                result["output_metadata"].append({
                    "cell_index": index,
                    "cell_number": cell_number,
                    "execution_count": cell.get("execution_count"),
                    "output_count": len(outputs),
                    "output_types": [
                        output.get("output_type", "unknown")
                        for output in outputs
                    ],
                })

    except Exception as error:
        result["status"] = "failed"
        result["error"] = (
            f"{type(error).__name__}: {error}"
        )

    return result
