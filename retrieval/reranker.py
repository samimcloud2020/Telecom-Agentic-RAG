import torch

from functools import lru_cache
from sentence_transformers import CrossEncoder

from config.settings import (
    RERANKER_MODEL,
    RERANKER_TOP_K,
    RERANKER_BATCH_SIZE
)


@lru_cache(maxsize=1)
def load_reranker():

    device = "cuda" if torch.cuda.is_available() else "cpu"

    print(f"Reranker device: {device}")

    model = CrossEncoder(
        RERANKER_MODEL,
        device=device,
        max_length=512
    )

    if device == "cuda":
        model.half()

    return model


def rerank(query, results, top_k=RERANKER_TOP_K):

    if not results:
        return []

    model = load_reranker()

    pairs = [
        [query, item["content"]]
        for item in results
    ]

    scores = model.predict(
        pairs,
        batch_size=RERANKER_BATCH_SIZE,
        show_progress_bar=False,
        activation_fn=torch.nn.Sigmoid()
    )

    ranked = []

    for item, score in zip(results, scores, strict=True):

        ranked.append({
            **item,
            "reranker_score": float(score)
        })

    ranked.sort(
        key=lambda x: x["reranker_score"],
        reverse=True
    )

    return ranked[:top_k]
