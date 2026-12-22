from src.repository_doctor.agents.agent_nodes import run_agent
from src.repository_doctor.agents.aggregator import aggregate_findings


def test_aggregator_combines_results():

    state = {
        "repository": "test/project",
        "agent_results": [
            {
                "agent_name": "Security Agent",
                "status": "success",
                "summary": "Security reviewed.",
                "findings": [
                    {
                        "title": "Unsafe eval",
                        "severity": "high",
                        "file": "app.py",
                        "line": 10,
                    }
                ],
                "recommendations": ["Avoid eval."],
            },
            {
                "agent_name": "Quality Agent",
                "status": "success",
                "summary": "Quality reviewed.",
                "findings": [],
                "recommendations": ["Improve type hints."],
            },
        ],
    }

    result = aggregate_findings(state)

    report = result["final_report"]

    assert report["repository"] == "test/project"
    assert report["total_findings"] == 1
    assert report["high_findings"] == 1
    assert len(report["recommendations"]) == 2


def test_agent_handles_api_failure(monkeypatch):

    def mock_generation(*args, **kwargs):
        raise RuntimeError("API unavailable")

    monkeypatch.setattr(
        "src.repository_doctor.agents.agent_nodes.generate_completion_with_provider",
        mock_generation,
    )

    state = {
        "repository": "test/repository",
        "repository_summary": {},
        "static_findings": [],
        "code_structure": {},
    }

    result = run_agent(state, "Security Agent", "You are a security expert.")

    assert len(result["agent_results"]) == 1
    assert result["agent_results"][0]["status"] == "failed"
    assert "API unavailable" in result["agent_results"][0]["summary"]
