from langgraph.graph import END, START, StateGraph

from .agent_nodes import (
    architecture_agent,
    documentation_agent,
    quality_agent,
    security_agent,
    testing_agent,
)
from .aggregator import aggregate_findings
from .state import RepositoryAgentState


def build_repository_graph():

    builder = StateGraph(RepositoryAgentState)

    builder.add_node("architecture", architecture_agent)
    builder.add_node("quality", quality_agent)
    builder.add_node("security", security_agent)
    builder.add_node("testing", testing_agent)
    builder.add_node("documentation", documentation_agent)
    builder.add_node("aggregator", aggregate_findings)

    # Execute agents sequentially to reduce LLM request pressure.
    builder.add_edge(START, "architecture")
    builder.add_edge("architecture", "quality")
    builder.add_edge("quality", "security")
    builder.add_edge("security", "testing")
    builder.add_edge("testing", "documentation")
    builder.add_edge("documentation", "aggregator")

    builder.add_edge("aggregator", END)

    return builder.compile()


repository_graph = build_repository_graph()


def analyze_repository_with_agents(
    repository: str,
    repository_path: str,
    repository_summary: dict,
    static_findings: list,
    code_structure: dict | None = None,
) -> dict:

    initial_state = {
        "repository": repository,
        "repository_path": repository_path,
        "repository_summary": repository_summary,
        "static_findings": static_findings,
        "code_structure": code_structure or {},
        "agent_results": [],
        "final_report": {},
    }

    result = repository_graph.invoke(initial_state)

    return result["final_report"]
