from config.settings import (
    RELEVANCE_THRESHOLD,
    MAX_CONTEXT_CHUNKS,
    MAX_RETRIEVAL_RETRIES
)


def evaluate_context(results, retry_count=0):

    relevant = [
        item for item in results
        if item["reranker_score"] >= RELEVANCE_THRESHOLD
    ]

    relevant.sort(
        key=lambda x: x["reranker_score"],
        reverse=True
    )

    relevant = relevant[:MAX_CONTEXT_CHUNKS]

    best_score = max(
        (item["reranker_score"] for item in results),
        default=0.0
    )

    if relevant:
        action = "generate"

    elif retry_count < MAX_RETRIEVAL_RETRIES:
        action = "rewrite"

    else:
        action = "fallback"

    return {
        "action": action,
        "is_relevant": bool(relevant),
        "best_score": best_score,
        "retrieved_count": len(results),
        "accepted_count": len(relevant),
        "retry_count": retry_count,
        "documents": relevant
    }
