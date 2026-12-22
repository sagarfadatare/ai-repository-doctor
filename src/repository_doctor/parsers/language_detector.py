
from pathlib import Path

EXTENSION_LANGUAGE_MAP = {
    # Programming languages
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".java": "java",
    ".go": "go",
    ".rs": "rust",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".c": "c",
    ".cs": "csharp",
    ".php": "php",
    ".rb": "ruby",
    ".swift": "swift",
    ".kt": "kotlin",

    # Frontend
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "scss",

    # Data and query languages
    ".sql": "sql",
    ".json": "json",
    ".xml": "xml",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".md": "markdown",
    ".rst": "markdown",
}


def detect_language(file_path: str) -> str:
    path = Path(file_path)

    if path.name.lower() == "dockerfile":
        return "dockerfile"

    if path.name.lower() in {
        "requirements.txt",
        "pipfile",
        "makefile",
    }:
        return "configuration"

    if path.suffix.lower() == ".ipynb":
        return "jupyter"

    return EXTENSION_LANGUAGE_MAP.get(
        path.suffix.lower(),
        "unknown"
    )
