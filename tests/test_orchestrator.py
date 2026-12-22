
from src.repository_doctor.agents.orchestrator import (
    analyze_repository_with_agents,
)


def test_orchestrator_end_to_end():

    repository_summary = {
        "total_files": 10,
        "python_files": 5,
        "languages": ["Python"],
    }

    static_findings = []

    code_structure = {
        "functions": ["main", "process_data"],
        "classes": ["DataProcessor"],
        "imports": ["pandas", "numpy"],
    }

    report = analyze_repository_with_agents(
        repository="test/sample-repository",
        repository_path=".",
        repository_summary=repository_summary,
        static_findings=static_findings,
        code_structure=code_structure,
    )

    assert isinstance(report, dict)
    assert "repository" in report
    assert "overall_summary" in report
    assert "agents" in report
    assert "total_findings" in report
    assert "recommendations" in report

    assert report["repository"] == "test/sample-repository"
    assert len(report["agents"]) == 5

    print("\n========== AGENT-WISE RESULTS ==========")

    for agent in report["agents"]:
        print("\nAgent:", agent["agent_name"])
        print("Status:", agent["status"])
        print("Provider:", agent.get("provider_used"))
        print("Summary:", agent["summary"])

    print("\n========== FINAL REPORT ==========")
    print("Total agents:", len(report["agents"]))
    print("Successful agents:", report.get("agent_success_count"))
    print("Failed agents:", report.get("agent_failure_count"))
