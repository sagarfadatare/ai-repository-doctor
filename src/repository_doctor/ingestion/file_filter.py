
from pathlib import PurePosixPath

EXCLUDED_DIRS = {
    ".git",
    ".github",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".idea",
    ".pytest_cache",
    "site-packages"
}

EXCLUDED_FILES = {
    ".DS_Store",
    "Thumbs.db",
    "package-lock.json",
    "yarn.lock",
    "poetry.lock"
}

ALLOWED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".rs",
    ".cpp",
    ".c",
    ".h",
    ".cs",
    ".php",
    ".rb",
    ".swift",
    ".kt",
    ".sql",
    ".html",
    ".css",
    ".scss",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".md",
    ".txt",
    ".sh",
    ".dockerfile"
}


def should_include_file(path: str) -> bool:

    file_path = PurePosixPath(path)

    if file_path.name in EXCLUDED_FILES:
        return False

    if any(
        part in EXCLUDED_DIRS
        for part in file_path.parts
    ):
        return False

    if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        return False

    return True
