
import json
import logging

from ..llm.provider_router import generate_completion_with_provider
from .context_manager import build_context_chunks
from .prompts import (
    ARCHITECTURE_PROMPT,
    QUALITY_PROMPT,
    DOCUMENTATION_PROMPT,
    SECURITY_PROMPT,
    TESTING_PROMPT,
)
from .schemas import AgentFinding, AgentResult

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# Backward-compatible context builder
# ---------------------------------------------------------

def build_context(state: dict, agent_name: str) -> str:
    """Build JSON context for existing callers and tests."""

    code_structure = state.get("code_structure", {})
    static_findings = state.get("static_findings", [])

    if agent_name == "Security Agent":
        static_findings = [
            item for item in static_findings
            if isinstance(item, dict)
            and item.get("category") == "security"
        ]

    elif agent_name == "Code Quality Agent":
        static_findings = [
            item for item in static_findings
            if isinstance(item, dict)
            and item.get("category") == "code_quality"
        ]

    file_analyses = []

    for analysis in code_structure.get("files", []):
        file_context = {
            "file": analysis.get("file"),
            "language": analysis.get("language"),
            "status": analysis.get("status"),
            "functions": analysis.get("functions", []),
            "classes": analysis.get("classes", []),
            "imports": analysis.get("imports", []),
            "exports": analysis.get("exports", []),
            "syntax_errors": analysis.get("syntax_errors", []),
            "metrics": analysis.get("metrics", {}),
        }

        if analysis.get("language") == "jupyter":
            file_context.update({
                "code_cells": analysis.get("code_cells", 0),
                "markdown_cells": analysis.get("markdown_cells", 0),
                "notebook_code": analysis.get("code_cell_sources", []),
                "notebook_documentation": analysis.get(
                    "documentation", []
                ),
                "output_metadata": analysis.get(
                    "output_metadata", []
                ),
            })

        file_analyses.append(file_context)

    context = {
        "repository": state.get("repository", ""),
        "repository_summary": state.get("repository_summary", {}),
        "repository_statistics": code_structure,
        "file_analyses": file_analyses,
        "static_findings": static_findings,
    }

    return json.dumps(
        context,
        ensure_ascii=False,
        default=str
    )


# ---------------------------------------------------------
# JSON response extraction
# ---------------------------------------------------------

def extract_json_response(response: str) -> dict:
    """Extract JSON from plain text or Markdown-fenced responses."""

    if not response:
        raise ValueError("Empty response received from LLM.")

    cleaned_response = response.strip()

    if cleaned_response.startswith("```"):
        lines = cleaned_response.splitlines()

        if lines:
            lines = lines[1:]

        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]

        cleaned_response = "\n".join(lines).strip()

    try:
        parsed = json.loads(cleaned_response)

    except json.JSONDecodeError:
        start = cleaned_response.find("{")
        end = cleaned_response.rfind("}")

        if start == -1 or end == -1 or end <= start:
            raise ValueError(
                "No valid JSON object found in LLM response."
            )

        parsed = json.loads(cleaned_response[start:end + 1])

    if not isinstance(parsed, dict):
        raise ValueError("LLM response must be a JSON object.")

    return parsed


# ---------------------------------------------------------
# Agent result helper
# ---------------------------------------------------------

def create_agent_state_update(agent_result: dict) -> dict:
    """
    Return one new agent result.

    RepositoryAgentState uses operator.add, so LangGraph
    automatically combines this list with existing results.
    """

    return {
        "agent_results": [agent_result]
    }


# ---------------------------------------------------------
# Agent execution
# ---------------------------------------------------------

def run_agent(
    state: dict,
    agent_name: str,
    system_prompt: str
) -> dict:
    """
    Execute an AI agent using chunked repository context.

    Returns a LangGraph state update containing one agent result.
    """

    logger.info("Starting %s", agent_name)

    all_findings = []
    all_recommendations = []
    summaries = []
    providers_used = []
    errors = []

    successful_chunks = 0
    failed_chunks = 0

    try:
        context_chunks = build_context_chunks(
            state=state,
            agent_name=agent_name
        )

        if not context_chunks:
            raise ValueError("No repository context available.")

        for chunk_number, context in enumerate(
            context_chunks,
            start=1
        ):
            logger.info(
                "%s processing chunk %s/%s",
                agent_name,
                chunk_number,
                len(context_chunks)
            )

            user_prompt = f"""
Analyze the following repository context.

Agent: {agent_name}

Context chunk: {chunk_number}/{len(context_chunks)}

Repository Context:
{context}

Return ONLY a valid JSON object using this structure:

{{
    "summary": "Short analysis summary",
    "findings": [
        {{
            "title": "Finding title",
            "severity": "critical|high|medium|low|info",
            "description": "Detailed explanation",
            "file": "File path or null",
            "line": 1,
            "recommendation": "Suggested improvement",
            "evidence": "Evidence from repository or null",
            "confidence": 0.8
        }}
    ],
    "recommendations": [
        "Actionable recommendation"
    ]
}}

Important:
- Do not invent files, code, or execution results.
- Base findings only on supplied repository context.
- Use null when file or line information is unavailable.
- Do not report assumptions as confirmed defects.
- Avoid duplicate findings.
- Return empty arrays when no findings are supported.
"""

            try:
                # Provider router does not accept temperature.
                response, provider_used = (
                    generate_completion_with_provider(
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        max_tokens=900
                    )
                )

                parsed_response = extract_json_response(response)

                chunk_findings = parsed_response.get(
                    "findings", []
                )

                chunk_recommendations = parsed_response.get(
                    "recommendations", []
                )

                chunk_summary = parsed_response.get(
                    "summary", ""
                )

                if not isinstance(chunk_findings, list):
                    chunk_findings = []

                if not isinstance(chunk_recommendations, list):
                    chunk_recommendations = []

                if isinstance(chunk_summary, str) and chunk_summary:
                    summaries.append(chunk_summary)

                all_findings.extend(
                    finding
                    for finding in chunk_findings
                    if isinstance(finding, dict)
                )

                all_recommendations.extend(
                    recommendation
                    for recommendation in chunk_recommendations
                    if isinstance(recommendation, str)
                )

                if provider_used:
                    providers_used.append(str(provider_used))

                successful_chunks += 1

            except Exception as chunk_error:
                failed_chunks += 1
                errors.append(str(chunk_error))

                logger.exception(
                    "%s failed on chunk %s: %s",
                    agent_name,
                    chunk_number,
                    chunk_error
                )

        # -------------------------------------------------
        # Handle complete failure
        # -------------------------------------------------

        if successful_chunks == 0:
            error_details = "; ".join(errors)

            agent_result = AgentResult(
                agent_name=agent_name,
                status="failed",
                summary=(
                    f"Agent execution failed: {error_details}"
                    if error_details
                    else "Agent could not analyze repository context."
                ),
                findings=[],
                recommendations=[],
                provider_used=None
            ).model_dump()

            return create_agent_state_update(agent_result)

        # -------------------------------------------------
        # Deduplicate findings
        # -------------------------------------------------

        unique_findings = {}

        for finding in all_findings:
            title = finding.get("title", "")

            key = (
                finding.get("file"),
                finding.get("line"),
                title.strip().lower()
                if isinstance(title, str)
                else str(title).lower()
            )

            existing = unique_findings.get(key)

            if existing is None:
                unique_findings[key] = finding
                continue

            existing_confidence = existing.get("confidence", 0)
            new_confidence = finding.get("confidence", 0)

            if new_confidence > existing_confidence:
                unique_findings[key] = finding

        # -------------------------------------------------
        # Deduplicate recommendations
        # -------------------------------------------------

        unique_recommendations = []
        seen_recommendations = set()

        for recommendation in all_recommendations:
            normalized = recommendation.strip().lower()

            if normalized and normalized not in seen_recommendations:
                seen_recommendations.add(normalized)
                unique_recommendations.append(
                    recommendation.strip()
                )

        # -------------------------------------------------
        # Validate findings using Pydantic
        # -------------------------------------------------

        validated_findings = []

        for finding in unique_findings.values():
            try:
                validated = AgentFinding(**finding)

                validated_findings.append(
                    validated.model_dump()
                )

            except Exception as validation_error:
                logger.warning(
                    "Skipping invalid finding from %s: %s",
                    agent_name,
                    validation_error
                )

        # -------------------------------------------------
        # Build final agent result
        # -------------------------------------------------

        combined_summary = " ".join(summaries[:3])

        if failed_chunks:
            combined_summary += (
                f" Partial analysis: {failed_chunks} of "
                f"{len(context_chunks)} context chunks failed."
            )

        unique_providers = list(dict.fromkeys(providers_used))

        agent_result = AgentResult(
            agent_name=agent_name,
            status="success",
            summary=combined_summary or "Analysis completed.",
            findings=validated_findings,
            recommendations=unique_recommendations,
            provider_used=", ".join(unique_providers) or None
        ).model_dump()

        return create_agent_state_update(agent_result)

    except Exception as error:
        logger.exception(
            "%s execution failed: %s",
            agent_name,
            error
        )

        agent_result = AgentResult(
            agent_name=agent_name,
            status="failed",
            summary=f"Agent execution failed: {str(error)}",
            findings=[],
            recommendations=[],
            provider_used=None
        ).model_dump()

        return create_agent_state_update(agent_result)


# ---------------------------------------------------------
# Individual LangGraph agent nodes
# ---------------------------------------------------------

def architecture_agent(state: dict) -> dict:
    return run_agent(
        state=state,
        agent_name="Architecture Agent",
        system_prompt=ARCHITECTURE_PROMPT
    )


def quality_agent(state: dict) -> dict:
    return run_agent(
        state=state,
        agent_name="Code Quality Agent",
        system_prompt=QUALITY_PROMPT
    )


def security_agent(state: dict) -> dict:
    return run_agent(
        state=state,
        agent_name="Security Agent",
        system_prompt=SECURITY_PROMPT
    )


def testing_agent(state: dict) -> dict:
    return run_agent(
        state=state,
        agent_name="Testing Agent",
        system_prompt=TESTING_PROMPT
    )


def documentation_agent(state: dict) -> dict:
    return run_agent(
        state=state,
        agent_name="Documentation Agent",
        system_prompt=DOCUMENTATION_PROMPT
    )
