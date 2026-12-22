
import json
import subprocess

from .base import create_finding


def analyze_with_semgrep(repo_path: str) -> list:

    command = [
        "semgrep",
        "scan",
        "--config",
        "p/security-audit",
        "--json",
        "--metrics=off",
        repo_path
    ]

    try:

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=300,
            encoding="utf-8",
            errors="replace",
            check=False
        )

        # Semgrep uses exit code 1 when findings exist.
        if result.returncode not in (0, 1):
            raise RuntimeError(
                result.stderr or "Semgrep execution failed"
            )

        report = json.loads(result.stdout or "{}")

        findings = []

        severity_map = {
            "ERROR": "high",
            "WARNING": "medium",
            "INFO": "info"
        }

        for issue in report.get("results", []):

            extra = issue.get("extra", {})

            severity_text = extra.get(
                "severity", "INFO"
            ).upper()

            finding = create_finding(
                rule_id=issue.get(
                    "check_id", "UNKNOWN"
                ),
                title=issue.get(
                    "check_id", "Semgrep finding"
                ),
                severity=severity_map.get(
                    severity_text, "info"
                ),
                category="security",
                file=issue.get("path", ""),
                line=issue.get(
                    "start", {}
                ).get("line", 1),
                message=extra.get(
                    "message",
                    "Potential issue detected"
                ),
                source="semgrep",
                evidence=extra.get("lines"),
                recommendation=(
                    "Review the security finding "
                    "and verify the affected code."
                )
            )

            findings.append(finding)

        return findings

    except subprocess.TimeoutExpired:
        raise RuntimeError(
            "Semgrep analysis timed out."
        )

    except json.JSONDecodeError:
        raise RuntimeError(
            "Semgrep returned invalid JSON."
        )
