from ingestion.database import get_connection

from config.settings import (
    LONG_TERM_MEMORY_DAYS,
    LONG_TERM_MEMORY_LIMIT
)


def save_memory(
    user_id,
    access_group,
    session_id,
    summary,
    memory_type="issue"
):

    if not summary.strip():
        raise ValueError("Empty memory")

    sql = """
        INSERT INTO memory.user_memories (
            user_id,
            access_group,
            session_id,
            memory_type,
            summary,
            expires_at
        )
        VALUES (
            %s, %s, %s, %s, %s,
            NOW() + (%s * INTERVAL '1 day')
        )
        ON CONFLICT (
            user_id,
            access_group,
            session_id,
            memory_type
        )
        DO UPDATE SET
            summary = EXCLUDED.summary,
            updated_at = NOW(),
            expires_at = EXCLUDED.expires_at

        RETURNING id
    """

    with get_connection() as conn:

        row = conn.execute(
            sql,
            (
                user_id,
                access_group,
                session_id,
                memory_type,
                summary[:1500],
                LONG_TERM_MEMORY_DAYS
            )
        ).fetchone()

    return row[0]


def get_memories(
    user_id,
    access_group,
    memory_type="issue"
):

    sql = """
        SELECT
            id,
            session_id,
            summary,
            updated_at
        FROM memory.user_memories
        WHERE user_id = %s
          AND access_group = %s
          AND memory_type = %s
          AND expires_at > NOW()
        ORDER BY updated_at DESC
        LIMIT %s
    """

    with get_connection() as conn:

        rows = conn.execute(
            sql,
            (
                user_id,
                access_group,
                memory_type,
                LONG_TERM_MEMORY_LIMIT
            )
        ).fetchall()

    return [
        {
            "id": row[0],
            "session_id": row[1],
            "summary": row[2],
            "updated_at": row[3].isoformat()
        }
        for row in rows
    ]


def delete_memories(user_id, access_group):

    with get_connection() as conn:

        result = conn.execute(
            """
            DELETE FROM memory.user_memories
            WHERE user_id = %s
              AND access_group = %s
            """,
            (user_id, access_group)
        )

        return result.rowcount


def cleanup_expired_memories():

    with get_connection() as conn:

        result = conn.execute(
            """
            DELETE FROM memory.user_memories
            WHERE expires_at <= NOW()
            """
        )

        return result.rowcount
