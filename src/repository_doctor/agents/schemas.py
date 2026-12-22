
from typing import Literal

from pydantic import BaseModel, Field


class AgentFinding(BaseModel):
    title: str

    severity: Literal[
        "critical",
        "high",
        "medium",
        "low",
        "info"
    ]

    description: str

    file: str | None = None

    line: int | None = None

    recommendation: str

    evidence: str | None = None

    confidence: float = Field(
        default=0.8,
        ge=0,
        le=1
    )


class AgentResult(BaseModel):
    agent_name: str

    status: Literal["success", "failed"]

    summary: str

    # Identifies the provider that generated the response.
    provider_used: str | None = None

    findings: list[AgentFinding] = Field(
        default_factory=list
    )

    recommendations: list[str] = Field(
        default_factory=list
    )


class RepositoryReport(BaseModel):
    repository: str

    overall_summary: str

    agents: list[AgentResult]

    total_findings: int

    critical_findings: int

    high_findings: int

    recommendations: list[str]
