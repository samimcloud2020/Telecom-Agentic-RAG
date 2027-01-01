from ingestion.embedding import generate_embeddings


def vector_search(conn, query, access_group, top_k=15):

    embedding = generate_embeddings([query])[0]

    sql = """
        SELECT
            c.id,
            c.parent_id,
            c.content,
            d.file_name,
            1 - (c.embedding <=> %s) AS score
        FROM knowledge.child_chunks c
        JOIN knowledge.parent_chunks p
            ON c.parent_id = p.id
        JOIN knowledge.documents d
            ON p.document_id = d.id
        WHERE d.access_group = %s
        ORDER BY c.embedding <=> %s
        LIMIT %s
    """

    rows = conn.execute(
        sql,
        (embedding, access_group, embedding, top_k)
    ).fetchall()

    return [
        {
            "id": row[0],
            "parent_id": row[1],
            "content": row[2],
            "source": row[3],
            "vector_score": float(row[4])
        }
        for row in rows
    ]
