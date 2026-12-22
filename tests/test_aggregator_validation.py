
from src.repository_doctor.agents.aggregator import (
    aggregate_findings,
    normalize_severity,
)


def test_normalize_severity():
    assert normalize_severity("HIGH") == "high"
    assert normalize_severity("critical") == "critical"
    assert normalize_severity("invalid") == "info"
    assert normalize_severity(None) == "info"


def test_aggregator_adds_agent_and_provider_attribution():

    state = {
        "repository": "test/repository",
        "agent_results": [
            {
                "agent_name": "Security Agent",
                "status": "success",
                "provider_used": "ollama",
                "findings": [
                    {
                        "title": "Unsafe eval",
                        "severity": "HIGH",
                        "description": "Use of eval detected.",
                        "file": "app.py",
                        "line": 10,
                        "recommendation": "Avoid eval.",
                        "confidence": 0.95,
                    }
                ],
                "recommendations": ["Avoid eval."],
            }
        ],
    }

    result = aggregate_findings(state)["final_report"]

    finding = result["findings"][0]

    assert finding["severity"] == "high"
    assert finding["source_agent"] == "Security Agent"
    assert finding["provider_used"] == "ollama"
    assert finding["confidence"] == 0.95

    assert result["high_findings"] == 1
    assert result["agent_success_count"] == 1


def test_invalid_confidence_is_normalized():

    state = {
        "repository": "test/repository",
        "agent_results": [
            {
                "agent_name": "Quality Agent",
                "status": "success",
                "findings": [
                    {
                        "title": "Test finding",
                        "severity": "medium",
                        "confidence": 5,
                    }
                ],
                "recommendations": [],
            }
        ],
    }

    result = aggregate_findings(state)["final_report"]

    assert result["findings"][0]["confidence"] == 0.8
