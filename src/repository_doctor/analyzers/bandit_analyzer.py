
import json
import subprocess

from .base import create_finding

SEVERITY_MAP = {
    "HIGH": "high",
    "MEDIUM": "medium",
    "LOW": "low"
}


def analyze_with_bandit(repo_path: str) -> list:

    command = [
        "bandit",
        "-r",
        repo_path,
        "-f",
        "json",
        "-q",
        "-s",
        "B101"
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
                result.stderr or "Bandit execution failed"
            )

        report = json.loads(result.stdout or "{}")

        findings = []

        for issue in report.get("results", []):

            severity = SEVERITY_MAP.get(
                issue.get("issue_severity", "LOW"),
                "low"
            )

            finding = create_finding(
                rule_id=issue.get("test_id", "UNKNOWN"),
                title=issue.get("test_name", "Security issue"),
                severity=severity,
                category="security",
                file=issue.get("filename", ""),
                line=issue.get("line_number", 1),
                message=issue.get("issue_text", ""),
                source="bandit",
                evidence=issue.get("code", ""),
                recommendation=(
                    "Review the flagged code and "
                    "follow the security recommendation."
                )
            )

            findings.append(finding)

        return findings

    except subprocess.TimeoutExpired:
        raise RuntimeError("Bandit analysis timed out.")
