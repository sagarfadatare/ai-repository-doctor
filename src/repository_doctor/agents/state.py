
import operator
from typing import Annotated, TypedDict


class RepositoryAgentState(TypedDict):

    repository: str

    repository_path: str

    repository_summary: dict

    static_findings: list

    code_structure: dict

    agent_results: Annotated[
        list,
        operator.add
    ]

    final_report: dict
