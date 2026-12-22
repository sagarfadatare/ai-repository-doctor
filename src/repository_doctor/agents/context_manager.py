
import json
from typing import Any


DEFAULT_CHUNK_SIZE = 12000


def _serialize(data: dict) -> str:
    return json.dumps(
        data,
        ensure_ascii=False,
        default=str,
    )


def _get_agent_findings(
    static_findings: list,
    agent_name: str,
) -> list:
    if agent_name == "Security Agent":
        return [
            item for item in static_findings
            if isinstance(item, dict)
            and item.get("category") == "security"
        ]

    if agent_name == "Code Quality Agent":
        return [
            item for item in static_findings
            if isinstance(item, dict)
            and item.get("category") == "code_quality"
        ]

    return [
        item for item in static_findings
        if isinstance(item, dict)
    ]


def _build_file_units(file_analysis: dict) -> list[dict]:
    """
    Convert one file analysis into independently
    identifiable context units.
    """

    file_name = file_analysis.get("file", "unknown")
    language = file_analysis.get("language", "unknown")

    base = {
        "file": file_name,
        "language": language,
        "status": file_analysis.get("status"),
    }

    units = []

    # Preserve general code intelligence.
    structure = {
        **base,
        "functions": file_analysis.get("functions", []),
        "classes": file_analysis.get("classes", []),
        "imports": file_analysis.get("imports", []),
        "exports": file_analysis.get("exports", []),
        "syntax_errors": file_analysis.get("syntax_errors", []),
        "metrics": file_analysis.get("metrics", {}),
    }

    if any(
        structure.get(key)
        for key in (
            "functions",
            "classes",
            "imports",
            "exports",
            "syntax_errors",
            "metrics",
        )
    ):
        units.append({
            "unit_type": "file_structure",
            "content": structure,
        })

    # Split notebook code into individual cells.
    for cell in file_analysis.get("code_cell_sources", []):
        units.append({
            "unit_type": "notebook_code_cell",
            "content": {
                **base,
                "cell_number": cell.get("cell_number"),
                "cell_index": cell.get("cell_index"),
                "source": cell.get("source", ""),
            },
        })

    # Split notebook Markdown into individual cells.
    for cell in file_analysis.get("documentation", []):
        units.append({
            "unit_type": "notebook_markdown_cell",
            "content": {
                **base,
                "cell_number": cell.get("cell_number"),
                "cell_index": cell.get("cell_index"),
                "content": cell.get("content", ""),
            },
        })

    # Keep output metadata separate from actual output data.
    for output in file_analysis.get("output_metadata", []):
        units.append({
            "unit_type": "notebook_output_metadata",
            "content": {
                **base,
                "cell_number": output.get("cell_number"),
                "execution_count": output.get("execution_count"),
                "output_count": output.get("output_count", 0),
                "output_types": output.get("output_types", []),
            },
        })

    return units


def build_context_chunks(
    state: dict,
    agent_name: str,
    max_chars: int = DEFAULT_CHUNK_SIZE,
) -> list[str]:
    """
    Build valid JSON context chunks for an AI agent.

    Every chunk contains repository metadata and a subset
    of file analysis units. No JSON string is cut mid-way.
    """

    if max_chars < 2000:
        raise ValueError(
            "max_chars must be at least 2000."
        )

    code_structure = state.get("code_structure", {})

    metadata = {
        "repository": state.get("repository", ""),
        "repository_summary": state.get(
            "repository_summary", {}
        ),
        "repository_statistics": {
            "total_repository_files": code_structure.get(
                "total_repository_files", 0
            ),
            "total_files_analyzed": code_structure.get(
                "total_files_analyzed", 0
            ),
            "python_files_analyzed": code_structure.get(
                "python_files_analyzed", 0
            ),
            "notebook_files_detected": code_structure.get(
                "notebook_files_detected", 0
            ),
            "notebook_files_analyzed": code_structure.get(
                "notebook_files_analyzed", 0
            ),
            "total_notebook_code_cells": code_structure.get(
                "total_notebook_code_cells", 0
            ),
            "total_notebook_markdown_cells": code_structure.get(
                "total_notebook_markdown_cells", 0
            ),
            "language_counts": code_structure.get(
                "language_counts", {}
            ),
            "total_functions": code_structure.get(
                "total_functions", 0
            ),
            "total_classes": code_structure.get(
                "total_classes", 0
            ),
            "total_imports": code_structure.get(
                "total_imports", 0
            ),
            "total_syntax_errors": code_structure.get(
                "total_syntax_errors", 0
            ),
        },
        "file_inventory": code_structure.get(
            "file_inventory", []
        )[:200],
        "documentation": code_structure.get(
            "documentation", {}
        ),
        "configuration": code_structure.get(
            "configuration", {}
        ),
        "dependency_graph": code_structure.get(
            "dependency_graph", {}
        ),
        "static_findings": _get_agent_findings(
            state.get("static_findings", []),
            agent_name,
        ),
    }

    base_size = len(_serialize(metadata))

    if base_size >= max_chars:
        raise ValueError(
            "Repository metadata exceeds the context budget. "
            "Reduce documentation, configuration or inventory "
            "content before building context chunks."
        )

    # Convert files into independently identifiable units.
    units = []

    for analysis in code_structure.get("files", []):
        if not isinstance(analysis, dict):
            continue

        units.extend(_build_file_units(analysis))

    # Pack units without cutting JSON.
    chunks = []
    current_units = []

    for unit in units:

        candidate_units = current_units + [unit]

        candidate = {
            **metadata,
            "context_units": candidate_units,
        }

        candidate_text = _serialize(candidate)

        if len(candidate_text) <= max_chars:
            current_units = candidate_units
            continue

        if current_units:
            chunks.append(
                _serialize({
                    **metadata,
                    "context_units": current_units,
                })
            )

            current_units = []

        single_unit_text = _serialize({
            **metadata,
            "context_units": [unit],
        })

        if len(single_unit_text) <= max_chars:
            current_units = [unit]
        else:
            # Do not silently lose oversized units.
            # Store a shortened representation with a warning.
            content = unit.get("content", {})

            if isinstance(content, dict):
                shortened = content.copy()

                for key in ("source", "content"):
                    value = shortened.get(key)

                    if isinstance(value, str):
                        shortened[key] = value[:2000]
                        shortened[f"{key}_truncated"] = True

                shortened_unit = {
                    "unit_type": unit["unit_type"],
                    "content": shortened,
                    "truncated": True,
                }

                shortened_text = _serialize({
                    **metadata,
                    "context_units": [shortened_unit],
                })

                if len(shortened_text) <= max_chars:
                    current_units = [shortened_unit]
                else:
                    raise ValueError(
                        f"Context unit is too large: "
                        f"{unit.get('unit_type')}"
                    )
            else:
                raise ValueError(
                    "Unable to fit context unit into chunk."
                )

    if current_units:
        chunks.append(
            _serialize({
                **metadata,
                "context_units": current_units,
            })
        )

    # Even repositories with no parsed files receive
    # one metadata-only context chunk.
    if not chunks:
        chunks.append(_serialize({
            **metadata,
            "context_units": [],
        }))

    # Verify every chunk is valid JSON and within budget.
    for chunk in chunks:
        json.loads(chunk)

        if len(chunk) > max_chars:
            raise ValueError(
                "Generated context chunk exceeds size limit."
            )

    return chunks
