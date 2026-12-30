import logging
import time

from redis.exceptions import RedisError

from agent.service import run_agent

from memory.short_term import (
    get_history,
    save_turn
)

from memory.contextualizer import contextualize_query


def run_session_agent(
    query,
    user_id,
    session_id,
    access_group
):

    start = time.perf_counter()

    # Step 1: Load session memory
    try:

        history = get_history(
            user_id,
            session_id,
            access_group
        )

    except RedisError:

        logging.warning("Valkey memory read unavailable")
        history = []

    # Step 2: Resolve follow-up question
    contextual_query = contextualize_query(
        query,
        history
    )

    # Step 3: Execute existing LangGraph agent
    result = run_agent(
        query=contextual_query,
        access_group=access_group
    )

    # Step 4: Save conversation
    try:

        save_turn(
            user_id=user_id,
            session_id=session_id,
            access_group=access_group,
            query=query,
            answer=result["answer"],
            intent=result["intent"],
            status=result["status"]
        )

    except RedisError:

        logging.warning("Valkey memory write unavailable")

    # Step 5: Return response
    result["query"] = query
    result["contextual_query"] = contextual_query
    result["history_turns"] = len(history)
    result["session_id"] = session_id

    result["execution_path"] = (
        ["load_memory", "contextualize"]
        + result["execution_path"]
        + ["update_memory"]
    )

    result["latency"] = round(
        time.perf_counter() - start, 3
    )

    return result
