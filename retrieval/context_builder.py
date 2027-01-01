def build_context(documents):

    context_blocks = []
    sources = []

    for index, doc in enumerate(documents, 1):

        citation = f"S{index}"

        block = (
            f"[{citation}]\n"
            f"Source: {doc['source']}\n"
            f"Content:\n{doc['content']}"
        )

        context_blocks.append(block)

        sources.append({
            "citation": citation,
            "source": doc["source"],
            "document_id": doc["document_id"],
            "parent_id": doc["parent_id"],
            "version": doc["version"],
            "score": doc["reranker_score"]
        })

    return {
        "context": "\n\n".join(context_blocks),
        "sources": sources
    }
