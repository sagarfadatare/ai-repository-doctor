
from collections import Counter

VALID_SEVERITIES = {
    "critical",
    "high",
    "medium",
    "low",
    "info",
}


def normalize_severity(value):
    if not isinstance(value, str):
        return "info"

    severity = value.strip().lower()

    if severity not in VALID_SEVERITIES:
        return "info"

    return severity


def aggregate_findings(state: dict) -> dict:

    agent_results = state.get("agent_results", [])

    all_findings = []
    recommendations = []

    successful_agents = sum(
        1 for agent in agent_results
        if agent.get("status") == "success"
    )

    failed_agents = sum(
        1 for agent in agent_results
        if agent.get("status") != "success"
    )

    for agent in agent_results:

        if agent.get("status") != "success":
            continue

        agent_name = agent.get(
            "agent_name",
            "Unknown Agent"
        )

        provider_used = agent.get("provider_used")

        for finding in agent.get("findings", []):

            if not isinstance(finding, dict):
                continue

            normalized = finding.copy()

            normalized["severity"] = normalize_severity(
                finding.get("severity")
            )

            normalized["source_agent"] = agent_name
            normalized["provider_used"] = provider_used

            # Validate confidence.
            confidence = normalized.get("confidence", 0.8)

            if (
                not isinstance(confidence, (int, float))
                or isinstance(confidence, bool)
                or not 0 <= confidence <= 1
            ):
                confidence = 0.8

            normalized["confidence"] = float(confidence)

            # Basic validation of file and line references.
            if normalized.get("file") is not None:
                if not isinstance(normalized["file"], str):
                    normalized["file"] = None

            line = normalized.get("line")

            if (
                not isinstance(line, int)
                or isinstance(line, bool)
                or line < 1
            ):
                normalized["line"] = None

            all_findings.append(normalized)

        recommendations.extend(
            agent.get("recommendations", [])
        )

    # Deduplicate recommendations.
    recommendations = list(dict.fromkeys(
        item.strip()
        for item in recommendations
        if isinstance(item, str) and item.strip()
    ))

    # Deduplicate findings.
    unique_findings = {}

    for finding in all_findings:

        key = (
            finding.get("file"),
            finding.get("line"),
            finding.get("title", "").strip().lower()
            if isinstance(finding.get("title"), str)
            else ""
        )

        existing = unique_findings.get(key)

        if existing is None:
            unique_findings[key] = finding

        elif finding["confidence"] > existing["confidence"]:
            unique_findings[key] = finding

    findings = list(unique_findings.values())

    severity_counts = Counter(
        item["severity"]
        for item in findings
    )

    report = {
        "repository": state.get("repository", "Unknown"),
        "overall_summary": (
            f"Analysis completed by "
            f"{successful_agents} of {len(agent_results)} AI agents."
        ),
        "agents": agent_results,
        "total_findings": len(findings),
        "critical_findings": severity_counts["critical"],
        "high_findings": severity_counts["high"],
        "medium_findings": severity_counts["medium"],
        "low_findings": severity_counts["low"],
        "info_findings": severity_counts["info"],
        "findings": findings,
        "recommendations": recommendations,
        "agent_success_count": successful_agents,
        "agent_failure_count": failed_agents,
    }

    return {
        "final_report": report
    }
