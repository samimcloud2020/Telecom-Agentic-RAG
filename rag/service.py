import time

from llm.client import generate_response
from rag.prompts import SYSTEM_PROMPT, build_prompt
from rag.validator import get_cited_sources, validate_answer
from retrieval.service import retrieve_and_evaluate
from security.rag_security import is_safe_context

FALLBACK_MESSAGE = (
    "I could not find sufficient information in the "
    "available knowledge base. Please provide more "
    "details or contact customer support."
)


def ask_rag(query, access_group, retry_count=0, original_query=None):
    start = time.perf_counter()

    query = query.strip()

    if not query:
        return {
            "status": "clarify",
            "answer": "Please enter a question.",
            "sources": [],
        }

    # 1. Retrieve and evaluate documents
    retrieval = retrieve_and_evaluate(
        query=query,
        access_group=access_group,
        retry_count=retry_count,
    )

    # 2. Reject insufficient retrieval
    if retrieval["action"] != "generate":
        return {
            "status": retrieval["action"],
            "answer": FALLBACK_MESSAGE,
            "sources": [],
            "best_score": retrieval["best_score"],
            "retrieval_latency": retrieval["latency"],
            "generation_latency": 0,
            "total_latency": round(time.perf_counter() - start, 3),
        }

    # Security check before sending context to LLM (moved out of the return block above)
    if not is_safe_context(retrieval["context"]):
        return {
            "status": "fallback",
            "answer": FALLBACK_MESSAGE,
            "sources": [],
            "validation": "unsafe_context",
            "best_score": retrieval["best_score"],
            "retrieval_latency": retrieval["latency"],
            "generation_latency": 0,
            "total_latency": round(time.perf_counter() - start, 3),
        }

    # 3. Build grounded prompt
    prompt = build_prompt(
        query=original_query or query,
        context=retrieval["context"],
    )

    # 4. Generate answer using Ollama
    generation_start = time.perf_counter()

    answer = generate_response(
        user_prompt=prompt,
        system_prompt=SYSTEM_PROMPT,
        temperature=0.1,
        max_tokens=512,
    )

    generation_latency = round(time.perf_counter() - generation_start, 3)

    # 5. Validate citations
    valid, reason = validate_answer(
        answer,
        retrieval["sources"],
    )

    if valid:
        status = "success"
        sources = get_cited_sources(
            answer,
            retrieval["sources"],
        )
    else:
        status = "fallback"
        answer = FALLBACK_MESSAGE
        sources = []

    # 6. Return structured response
    return {
        "status": status,
        "answer": answer,
        "sources": sources,
        "validation": reason,
        "best_score": retrieval["best_score"],
        "retrieved_count": retrieval["retrieved_count"],
        "accepted_count": retrieval["accepted_count"],
        "retrieval_latency": retrieval["latency"],
        "generation_latency": generation_latency,
        "total_latency": round(time.perf_counter() - start, 3),
    }
