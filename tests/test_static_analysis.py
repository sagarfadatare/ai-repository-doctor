
from pathlib import Path

from src.repository_doctor.analyzers.ruff_analyzer import (
    analyze_with_ruff
)

from src.repository_doctor.analyzers.bandit_analyzer import (
    analyze_with_bandit
)


def test_ruff_detects_unused_import(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text(
        "import os\n\nprint('hello')\n",
        encoding="utf-8"
    )

    findings = analyze_with_ruff(str(tmp_path))

    assert any(
        finding.rule_id == "F401"
        for finding in findings
    )


def test_bandit_detects_unsafe_eval(tmp_path):

    file = tmp_path / "sample.py"

    file.write_text(
        "user_input = '1 + 1'\n"
        "result = eval(user_input)\n",
        encoding="utf-8"
    )

    findings = analyze_with_bandit(str(tmp_path))

    assert any(
        finding.rule_id == "B307"
        for finding in findings
    )


def test_finding_has_correct_category():

    from src.repository_doctor.analyzers.base import create_finding

    finding = create_finding(
        rule_id="TEST001",
        title="Test issue",
        severity="low",
        category="code_quality",
        file="sample.py",
        line=1,
        message="Test message",
        source="test"
    )

    assert finding.category == "code_quality"
