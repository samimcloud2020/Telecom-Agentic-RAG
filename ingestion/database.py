import psycopg

from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb
from config.settings import DB_CONFIG


def get_connection():

    conn = psycopg.connect(
        **DB_CONFIG,
        autocommit=True
    )

    register_vector(conn)

    return conn


def is_processed(conn, path, file_hash):

    row = conn.execute(
        """
        SELECT 1 FROM knowledge.documents
        WHERE file_path = %s
        AND file_hash = %s
        """,
        (str(path), file_hash)
    ).fetchone()

    return row is not None


def save_document(conn, path, file_hash):

    row = conn.execute(
        """
        INSERT INTO knowledge.documents
        (file_name, file_path, file_hash)
        VALUES (%s, %s, %s)

        ON CONFLICT (file_path)
        DO UPDATE SET
            file_hash = EXCLUDED.file_hash,
            version = documents.version + 1,
            updated_at = NOW()

        RETURNING id
        """,
        (path.name, str(path), file_hash)
    ).fetchone()

    document_id = row[0]

    conn.execute(
        """
        DELETE FROM knowledge.parent_chunks
        WHERE document_id = %s
        """,
        (document_id,)
    )

    return document_id


def save_parent(conn, document_id, chunk, metadata):

    row = conn.execute(
        """
        INSERT INTO knowledge.parent_chunks
        (document_id, chunk_index, content, metadata)
        VALUES (%s, %s, %s, %s)
        RETURNING id
        """,
        (
            document_id,
            chunk["parent_index"],
            chunk["parent_text"],
            Jsonb(metadata)
        )
    ).fetchone()

    return row[0]


def save_children(conn, parent_id, children,
                  embeddings, metadata):

    rows = [
        (
            parent_id,
            index,
            text,
            vector,
            Jsonb(metadata)
        )
        for index, (text, vector)
        in enumerate(zip(children, embeddings, strict=True))
    ]

    with conn.cursor() as cursor:

        cursor.executemany(
            """
            INSERT INTO knowledge.child_chunks
            (parent_id, chunk_index, content,
             embedding, metadata)
            VALUES (%s, %s, %s, %s, %s)
            """,
            rows
        )
