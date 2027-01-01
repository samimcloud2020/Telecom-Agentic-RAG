from ingestion.database import get_connection


def fetch_parent_chunks(ranked_results, access_group):

    if not ranked_results:
        return []

    parent_ids = list(dict.fromkeys(
        item["parent_id"]
        for item in ranked_results
    ))

    sql = """
        SELECT
            p.id,
            p.document_id,
            p.content,
            p.metadata,
            d.file_name,
            d.version,
            p.chunk_index
        FROM knowledge.parent_chunks p
        JOIN knowledge.documents d
            ON p.document_id = d.id
        WHERE p.id = ANY(%s)
          AND d.access_group = %s
    """

    with get_connection() as conn:

        rows = conn.execute(
            sql,
            (parent_ids, access_group)
        ).fetchall()

    parent_map = {
        row[0]: {
            "parent_id": row[0],
            "document_id": row[1],
            "content": row[2],
            "metadata": row[3],
            "source": row[4],
            "version": row[5],
            "chunk_index": row[6]
        }
        for row in rows
    }

    results = []
    seen = set()

    for item in ranked_results:

        parent_id = item["parent_id"]

        if parent_id in seen:
            continue

        if parent_id not in parent_map:
            continue

        parent = parent_map[parent_id]

        parent["reranker_score"] = item["reranker_score"]
        parent["rrf_score"] = item["rrf_score"]
        parent["matched_child_id"] = item["id"]

        results.append(parent)

        seen.add(parent_id)

    return results
