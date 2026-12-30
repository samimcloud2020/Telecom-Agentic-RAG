import time

from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank
from retrieval.parent_retrieval import fetch_parent_chunks

from config.settings import (
    RETRIEVAL_TOP_K,
    RERANKER_TOP_K
)


def retrieve_context(query, access_group):

    if not query.strip():
        return []

    # Step 1: Hybrid search + RRF
    candidates = hybrid_search(
        query,
        access_group=access_group,
        top_k=RETRIEVAL_TOP_K
    )

    if not candidates:
        return []

    # Step 2: Cross-encoder reranking
    ranked = rerank(
        query,
        candidates,
        top_k=RERANKER_TOP_K
    )

    # Step 3: Parent retrieval
    parents = fetch_parent_chunks(
        ranked,
        access_group
    )

    # Step 4: Assign citation labels
    for index, parent in enumerate(parents, 1):
        parent["citation"] = f"S{index}"

    return parents


if __name__ == "__main__":

    while True:

        query = input("\nEnter query (exit to quit): ")

        if query.lower() == "exit":
            break

        start = time.perf_counter()

        results = retrieve_context(
            query,
            access_group="internal"
        )

        elapsed = time.perf_counter() - start

        print(f"\nRetrieved parents: {len(results)}")
        print(f"Retrieval time: {elapsed:.3f} seconds")

        for item in results:

            print("\n" + "=" * 60)
            print("Citation:", item["citation"])
            print("Source:", item["source"])
            print("Document ID:", item["document_id"])
            print("Parent ID:", item["parent_id"])
            print("Version:", item["version"])
            print("RRF Score:", round(item["rrf_score"], 6))
            print("Reranker Score:",
                  round(item["reranker_score"], 6))

            print("\nParent Context:")
            print(item["content"])

