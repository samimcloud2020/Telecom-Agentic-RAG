from typing import TypedDict


class AgentState(TypedDict, total=False):

    original_query: str
    current_query: str
    access_group: str

    intent: str
    retry_count: int

    result: dict
    answer: str
    sources: list

    status: str
    execution_path: list[str]
