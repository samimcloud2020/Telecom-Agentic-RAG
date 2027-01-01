def keyword_search(conn, query, access_group, top_k=15):

    sql = """
        WITH q AS (
            SELECT plainto_tsquery('simple', %s) AS search_query
        )
        SELECT
            c.id,
            c.parent_id,
            c.content,
            d.file_name,
            ts_rank_cd(c.search_vector, q.search_query) AS score
        FROM knowledge.child_chunks c
        JOIN knowledge.parent_chunks p
            ON c.parent_id = p.id
        JOIN knowledge.documents d
            ON p.document_id = d.id
        CROSS JOIN q
        WHERE c.search_vector @@ q.search_query
          AND d.access_group = %s
        ORDER BY score DESC, c.id
        LIMIT %s
    """

    rows = conn.execute(
        sql,
        (query, access_group, top_k)
    ).fetchall()

    return [
        {
            "id": row[0],
            "parent_id": row[1],
            "content": row[2],
            "source": row[3],
            "keyword_score": float(row[4])
        }
        for row in rows
    ]
