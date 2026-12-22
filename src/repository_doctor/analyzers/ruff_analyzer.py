
import json
import subprocess
from pathlib import Path

from .base import create_finding


def analyze_with_ruff(repo_path: str) -> list:

    findings = []

    command = [
        "ruff",
        "check",
        repo_path,
        "--output-format",
        "json"
    ]

    try:

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=120,
            encoding="utf-8",
            errors="replace",
            check=False
        )

        if result.returncode not in (0, 1):
            raise RuntimeError(
                result.stderr or "Ruff execution failed"
            )

        issues = json.loads(result.stdout or "[]")

        for issue in issues:

            code = issue.get("code", "UNKNOWN")

            location = issue.get(
                "location", {}
            )

            filename = issue.get("filename", "")

            severity = (
                "medium"
                if code.startswith(("F", "E9"))
                else "low"
            )

            finding = create_finding(
                rule_id=code,
                title=issue.get("message", "Lint issue"),
                severity=severity,
                category="code_quality",
                file=filename,
                line=location.get("row", 1),
                message=issue.get("message", ""),
                source="ruff",
                evidence=issue.get("cell"),
                recommendation=(
                    "Review the Ruff diagnostic and "
                    "apply the suggested correction."
                )
            )

            findings.append(finding)

    except subprocess.TimeoutExpired:
        raise RuntimeError("Ruff analysis timed out.")

    return findings
