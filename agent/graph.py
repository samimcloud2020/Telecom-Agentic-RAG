from langgraph.graph import StateGraph, START, END

from agent.state import AgentState

from agent.nodes import (
    intent_node,
    conversation_node,
    clarification_node,
    rag_node,
    rewrite_node,
    answer_node,
    fallback_node,
    route_intent,
    route_after_rag
)


def build_graph():

    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node("intent_router", intent_node)
    graph.add_node("conversation", conversation_node)
    graph.add_node("clarify", clarification_node)
    graph.add_node("rag", rag_node)
    graph.add_node("rewrite", rewrite_node)
    graph.add_node("answer", answer_node)
    graph.add_node("fallback", fallback_node)

    # Entry point
    graph.add_edge(START, "intent_router")

    # Intent routing
    graph.add_conditional_edges(
        "intent_router",
        route_intent,
        {
            "conversation": "conversation",
            "clarify": "clarify",
            "rag": "rag"
        }
    )

    # Retrieval decisions
    graph.add_conditional_edges(
        "rag",
        route_after_rag,
        {
            "answer": "answer",
            "rewrite": "rewrite",
            "fallback": "fallback"
        }
    )

    # Retry loop
    graph.add_edge("rewrite", "rag")

    # Exit points
    graph.add_edge("conversation", END)
    graph.add_edge("clarify", END)
    graph.add_edge("answer", END)
    graph.add_edge("fallback", END)

    return graph.compile()


agent_graph = build_graph()
