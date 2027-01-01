from agent.state import AgentState
from agent.router import classify_intent
from agent.rewriter import rewrite_query

from rag.service import ask_rag
from config.settings import MAX_RETRIEVAL_RETRIES


def intent_node(state: AgentState):

    intent = classify_intent(state["original_query"])

    return {
        "intent": intent,
        "execution_path": ["intent_router"]
    }


def conversation_node(state: AgentState):

    if state["intent"] == "thanks":

        answer = "You're welcome. Happy to help!"

    else:

        answer = (
            "Hello! I am your BSNL FTTH support assistant. "
            "How can I help you today?"
        )

    return {
        "answer": answer,
        "sources": [],
        "status": "success",
        "execution_path": state["execution_path"] +
                          ["conversation"]
    }


def clarification_node(state: AgentState):

    return {
        "answer": (
            "Could you please describe your issue in "
            "more detail, such as internet connectivity, "
            "router lights, or billing?"
        ),
        "sources": [],
        "status": "clarify",
        "execution_path": state["execution_path"] +
                          ["clarification"]
    }


def rag_node(state: AgentState):

    result = ask_rag(
        query=state["current_query"],
        original_query=state["original_query"],
        access_group=state["access_group"],
        retry_count=state["retry_count"]
    )

    return {
        "result": result,
        "status": result["status"],
        "execution_path": state["execution_path"] +
                          ["rag_service"]
    }


def rewrite_node(state: AgentState):

    rewritten = rewrite_query(
        state["original_query"]
    )

    return {
        "current_query": rewritten,
        "retry_count": state["retry_count"] + 1,
        "execution_path": state["execution_path"] +
                          ["query_rewrite"]
    }


def answer_node(state: AgentState):

    result = state["result"]

    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "status": "success",
        "execution_path": state["execution_path"] +
                          ["final_answer"]
    }


def fallback_node(state: AgentState):

    return {
        "answer": (
            "I could not find sufficient information "
            "in the available knowledge base. Please "
            "provide more details or contact customer support."
        ),
        "sources": [],
        "status": "fallback",
        "execution_path": state["execution_path"] +
                          ["fallback"]
    }


def route_intent(state: AgentState):

    if state["intent"] in {"greeting", "thanks"}:
        return "conversation"

    if state["intent"] == "clarify":
        return "clarify"

    return "rag"


def route_after_rag(state: AgentState):

    result = state["result"]

    if result["status"] == "success":
        return "answer"

    insufficient = (
        result["status"] == "rewrite"
        or result.get("validation") == "insufficient_context"
    )

    if (
        insufficient
        and state["retry_count"] < MAX_RETRIEVAL_RETRIES
    ):
        return "rewrite"

    return "fallback"
