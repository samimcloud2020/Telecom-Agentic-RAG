def reciprocal_rank_fusion(
    vector_results,
    keyword_results,
    k=60,
    top_k=10
):

    combined = {}

    for results in [vector_results, keyword_results]:

        for rank, item in enumerate(results, start=1):

            chunk_id = item["id"]

            if chunk_id not in combined:
                combined[chunk_id] = {
                    "rrf_score": 0.0
                }

            combined[chunk_id].update(item)

            combined[chunk_id]["rrf_score"] += (
                1.0 / (k + rank)
            )

    ranked = sorted(
        combined.values(),
        key=lambda x: x["rrf_score"],
        reverse=True
    )

    return ranked[:top_k]
