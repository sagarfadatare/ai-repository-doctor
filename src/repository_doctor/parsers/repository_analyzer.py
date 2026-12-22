
from collections import Counter
from pathlib import Path

from .dependency_extractor import extract_dependencies
from .notebook_parser import analyze_notebook
from .tree_sitter_parser import analyze_source_file


DOCUMENTATION_FILES = {
    "readme.md",
    "readme.rst",
    "readme.txt",
    "contributing.md",
    "changelog.md",
}

CONFIGURATION_FILES = {
    "requirements.txt",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "pipfile",
    "package.json",
    "package-lock.json",
    "dockerfile",
    "makefile",
    "tsconfig.json",
    "composer.json",
    "cargo.toml",
    "go.mod",
}

SUPPORTED_LANGUAGES = {
    "python",
    "javascript",
    "typescript",
    "tsx",
    "html",
    "css",
    "java",
    "c",
    "cpp",
    "go",
    "rust",
    "jupyter",
}


def analyze_repository_structure(
    repository_path: str,
    files: list[dict],
) -> dict:
    """
    Analyze a repository and collect multi-language
    code intelligence, including Jupyter notebooks.
    """

    root = Path(repository_path).resolve()

    analyses = []
    file_inventory = []
    documentation = {}
    configuration = {}

    language_counts = Counter()

    total_functions = 0
    total_classes = 0
    total_imports = 0
    total_syntax_errors = 0

    python_files_analyzed = 0
    notebook_files_detected = 0
    notebook_files_analyzed = 0

    total_notebook_code_cells = 0
    total_notebook_markdown_cells = 0

    unsupported_files = 0
    failed_files = 0

    for file_info in files:

        relative_path = Path(file_info["path"])
        file_path = (root / relative_path).resolve()

        # Security: prevent paths escaping repository root.
        if not file_path.is_relative_to(root):
            continue

        if not file_path.is_file():
            continue

        filename = file_path.name.lower()
        extension = file_path.suffix.lower()

        relative_name = str(relative_path).replace("\\", "/")

        file_inventory.append(relative_name)

        # Collect documentation.
        if filename in DOCUMENTATION_FILES:
            try:
                documentation[filename] = file_path.read_text(
                    encoding="utf-8",
                    errors="replace",
                )[:5000]
            except OSError:
                pass

        # Collect configuration information.
        if filename in CONFIGURATION_FILES:
            try:
                configuration[filename] = file_path.read_text(
                    encoding="utf-8",
                    errors="replace",
                )[:5000]
            except OSError:
                pass

        # Analyze Jupyter notebooks.
        if extension == ".ipynb":

            notebook_files_detected += 1

            try:
                analysis = analyze_notebook(str(file_path))

            except Exception as error:
                failed_files += 1

                analyses.append({
                    "file": relative_name,
                    "language": "jupyter",
                    "status": "failed",
                    "error": str(error),
                    "functions": [],
                    "classes": [],
                    "imports": [],
                    "syntax_errors": [],
                })

                continue

        # Analyze supported programming languages.
        else:

            try:
                analysis = analyze_source_file(str(file_path))

            except Exception as error:
                failed_files += 1

                analyses.append({
                    "file": relative_name,
                    "language": "unknown",
                    "status": "failed",
                    "error": str(error),
                    "functions": [],
                    "classes": [],
                    "imports": [],
                    "exports": [],
                    "syntax_errors": [],
                    "metrics": {},
                })

                continue

        language = analysis.get("language", "unknown")

        if language not in SUPPORTED_LANGUAGES:
            unsupported_files += 1
            continue

        # Store repository-relative file paths.
        analysis["file"] = relative_name

        analyses.append(analysis)

        language_counts[language] += 1

        if analysis.get("status") != "success":
            failed_files += 1
            continue

        # Python statistics.
        if language == "python":
            python_files_analyzed += 1

        # Notebook statistics.
        if language == "jupyter":

            notebook_files_analyzed += 1

            total_notebook_code_cells += analysis.get(
                "code_cells", 0
            )

            total_notebook_markdown_cells += analysis.get(
                "markdown_cells", 0
            )

        # Common code intelligence statistics.
        total_functions += len(
            analysis.get("functions", [])
        )

        total_classes += len(
            analysis.get("classes", [])
        )

        total_imports += len(
            analysis.get("imports", [])
        )

        total_syntax_errors += len(
            analysis.get("syntax_errors", [])
        )

    # Build dependency graph from successful analyses.
    dependency_graph = extract_dependencies(analyses)

    parsed_files = len(analyses)

    successful_files = sum(
        1
        for analysis in analyses
        if analysis.get("status") == "success"
    )

    return {

        # Repository inventory
        "total_repository_files": len(file_inventory),
        "file_inventory": file_inventory[:500],

        # Analysis statistics
        "total_files_analyzed": successful_files,
        "total_source_files_detected": parsed_files,

        "python_files_analyzed": python_files_analyzed,

        "notebook_files_detected": notebook_files_detected,
        "notebook_files_analyzed": notebook_files_analyzed,

        "total_notebook_code_cells": total_notebook_code_cells,
        "total_notebook_markdown_cells": total_notebook_markdown_cells,

        "unsupported_files": unsupported_files,
        "failed_files": failed_files,

        # Language statistics
        "language_counts": dict(language_counts),

        # Code intelligence
        "total_functions": total_functions,
        "total_classes": total_classes,
        "total_imports": total_imports,
        "total_syntax_errors": total_syntax_errors,

        # Detailed analysis
        "files": analyses[:100],
        "dependency_graph": dependency_graph,

        # Documentation and configuration
        "documentation": documentation,
        "configuration": configuration,
    }
