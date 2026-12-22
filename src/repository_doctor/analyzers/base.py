
from typing import Literal

from pydantic import BaseModel, Field


class Finding(BaseModel):

    rule_id: str

    title: str

    severity: Literal[
        "critical",
        "high",
        "medium",
        "low",
        "info"
    ]

    category: str

    file: str

    line: int = 1

    message: str

    source: str

    evidence: str | None = None

    recommendation: str | None = None

    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0
    )


def create_finding(
    rule_id: str,
    title: str,
    severity: str,
    category: str,
    file: str,
    line: int,
    message: str,
    source: str,
    evidence: str | None = None,
    recommendation: str | None = None
) -> Finding:

    return Finding(
        rule_id=rule_id,
        title=title,
        severity=severity,
        category=category,
        file=file,
        line=line,
        message=message,
        source=source,
        evidence=evidence,
        recommendation=recommendation
    )
