import time

from retrieval.pipeline import retrieve_context
from retrieval.evaluator import evaluate_context
from retrieval.context_builder import build_context


def retrieve_and_evaluate(
    query,
    access_group,
    retry_count=0
):

    start = time.perf_counter()

    results = retrieve_context(
        query,
        access_group=access_group
    )

    evaluation = evaluate_context(
        results,
        retry_count=retry_count
    )

    context = build_context(
        evaluation["documents"]
    )

    return {
        "query": query,
        "action": evaluation["action"],
        "is_relevant": evaluation["is_relevant"],
        "best_score": evaluation["best_score"],
        "retrieved_count": evaluation["retrieved_count"],
        "accepted_count": evaluation["accepted_count"],
        "retry_count": retry_count,
        "context": context["context"],
        "sources": context["sources"],
        "latency": round(time.perf_counter() - start, 3)
    }


if __name__ == "__main__":

    while True:

        query = input("\nEnter query (exit to quit): ")

        if query.lower() == "exit":
            break

        result = retrieve_and_evaluate(
            query,
            access_group="internal"
        )

        print("\n" + "=" * 60)
        print("Action:", result["action"])
        print("Relevant:", result["is_relevant"])
        print("Best Score:", round(result["best_score"], 5))
        print("Retrieved:", result["retrieved_count"])
        print("Accepted:", result["accepted_count"])
        print("Latency:", result["latency"], "seconds")

        if result["action"] == "generate":

            print("\n--- LLM READY CONTEXT ---")
            print(result["context"])

            print("\n--- SOURCES ---")

            for source in result["sources"]:
                print(source)

        elif result["action"] == "rewrite":

            print("\nInsufficient context.")
            print("Query rewrite required.")

        else:

            print("\nInsufficient information.")
            print("Human support required.")
