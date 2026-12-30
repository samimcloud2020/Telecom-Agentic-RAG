import time

from agent.graph import agent_graph


def run_agent(query, access_group):

    start = time.perf_counter()

    query = query.strip()

    initial_state = {
        "original_query": query,
        "current_query": query,
        "access_group": access_group,
        "retry_count": 0,
        "sources": [],
        "execution_path": []
    }

    result = agent_graph.invoke(
        initial_state,
        config={"recursion_limit": 12}
    )

    return {
        "query": result["original_query"],
        "final_query": result["current_query"],
        "intent": result["intent"],
        "answer": result["answer"],
        "sources": result.get("sources", []),
        "status": result["status"],
        "retry_count": result["retry_count"],
        "execution_path": result["execution_path"],
        "best_score": result.get(
            "result", {}
        ).get("best_score"),
        "latency": round(
            time.perf_counter() - start, 3
        )
    }
