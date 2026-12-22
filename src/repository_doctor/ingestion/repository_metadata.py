
from collections import Counter
from pathlib import Path

EXTENSION_LANGUAGE_MAP = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".go": "Go",
    ".rs": "Rust",
    ".cpp": "C++",
    ".c": "C",
    ".cs": "C#",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".kt": "Kotlin",
    ".sql": "SQL",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS"
}


def detect_languages(files: list[dict]) -> dict:

    counts = Counter()

    for file_info in files:

        extension = Path(
            file_info["path"]
        ).suffix.lower()

        language = EXTENSION_LANGUAGE_MAP.get(
            extension
        )

        if language:
            counts[language] += file_info["size"]

    total = sum(counts.values())

    distribution = {}

    for language, size in counts.items():

        distribution[language] = {
            "bytes": size,
            "percentage": round(
                (size / total) * 100, 2
            ) if total else 0
        }

    return distribution


def build_repository_summary(
    metadata: dict,
    files: list[dict]
) -> dict:

    languages = detect_languages(files)

    return {
        "repository": metadata["full_name"],
        "description": metadata.get("description"),
        "stars": metadata["stargazers_count"],
        "forks": metadata["forks_count"],
        "default_branch": metadata["default_branch"],
        "total_files": len(files),
        "total_size_bytes": sum(
            file["size"] for file in files
        ),
        "languages": languages
    }
