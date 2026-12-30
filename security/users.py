from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from ingestion.database import get_connection


hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=2
)

DUMMY_HASH = hasher.hash("unused-dummy-password")


def create_user(username, password, access_group):

    password_hash = hasher.hash(password)

    with get_connection() as conn:

        row = conn.execute(
            """
            INSERT INTO auth.users
            (username, password_hash, access_group)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (
                username.strip().lower(),
                password_hash,
                access_group
            )
        ).fetchone()

    return row[0]


def authenticate_user(username, password):

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT id, username, password_hash,
                   access_group, is_active, token_version
            FROM auth.users
            WHERE username = %s
            """,
            (username.strip().lower(),)
        ).fetchone()

    stored_hash = row[2] if row else DUMMY_HASH

    try:
        hasher.verify(stored_hash, password)

    except VerifyMismatchError:
        return None

    if not row or not row[4]:
        return None

    return {
        "user_id": str(row[0]),
        "username": row[1],
        "access_group": row[3],
        "token_version": row[5]
    }


def get_active_user(user_id):

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT id, username,
                   access_group, token_version
            FROM auth.users
            WHERE id = %s
              AND is_active = TRUE
            """,
            (int(user_id),)
        ).fetchone()

    if not row:
        return None

    return {
        "user_id": str(row[0]),
        "username": row[1],
        "access_group": row[2],
        "token_version": row[3]
    }
