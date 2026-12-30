from ingestion.database import get_connection
from retrieval.vector_search import vector_search
from retrieval.keyword_search import keyword_search
from retrieval.rrf import reciprocal_rank_fusion


def hybrid_search(query, access_group, top_k=10):

    if not query.strip():
        return []

    with get_connection() as conn:

        vector_results = vector_search(
            conn, query, access_group
        )

        keyword_results = keyword_search(
            conn, query, access_group
        )

    results = reciprocal_rank_fusion(
        vector_results,
        keyword_results,
        top_k=top_k
    )

    return results


if __name__ == "__main__":

    while True:

        query = input("\nEnter query (exit to quit): ")

        if query.lower() == "exit":
            break

        results = hybrid_search(
            query,
            access_group="internal"
        )

        print(f"\nRetrieved {len(results)} chunks")

        for rank, result in enumerate(results, 1):

            print("\n" + "=" * 60)
            print("Rank:", rank)
            print("Source:", result["source"])
            print("Child ID:", result["id"])
            print("Parent ID:", result["parent_id"])
            print("RRF Score:", round(result["rrf_score"], 6))
            print("Vector Score:", result.get("vector_score"))
            print("Keyword Score:", result.get("keyword_score"))
            print("\nContent:")
            print(result["content"])
