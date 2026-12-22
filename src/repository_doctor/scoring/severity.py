
from collections import Counter


def summarize_severity(findings: list[dict]) -> dict:

    counts = Counter(
        finding["severity"]
        for finding in findings
    )

    return {
        "critical": counts["critical"],
        "high": counts["high"],
        "medium": counts["medium"],
        "low": counts["low"],
        "info": counts["info"],
        "total": len(findings)
    }
