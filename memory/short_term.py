import json
import redis
import hashlib

from datetime import datetime, timezone

from config.settings import (
    VALKEY_HOST,
    VALKEY_PORT,
    VALKEY_DB,
    SESSION_TTL,
    MAX_HISTORY_TURNS
)


client = redis.Redis(
    host=VALKEY_HOST,
    port=VALKEY_PORT,
    db=VALKEY_DB,
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3
)


def session_key(user_id, session_id, access_group):

    identity = json.dumps(
        [user_id, session_id, access_group]
    )

    digest = hashlib.sha256(
        identity.encode()
    ).hexdigest()

    return f"rag:session:{digest}"


def save_turn(
    user_id,
    session_id,
    access_group,
    query,
    answer,
    intent,
    status
):

    key = session_key(
        user_id,
        session_id,
        access_group
    )

    turn = {
        "user": query[:1000],
        "assistant": answer[:1500],
        "intent": intent,
        "status": status,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }

    with client.pipeline(transaction=True) as pipe:

        pipe.rpush(
            key,
            json.dumps(turn, ensure_ascii=False)
        )

        pipe.ltrim(key, -MAX_HISTORY_TURNS, -1)

        pipe.expire(key, SESSION_TTL)

        pipe.execute()


def get_history(user_id, session_id, access_group):

    key = session_key(
        user_id,
        session_id,
        access_group
    )

    records = client.lrange(key, 0, -1)

    return [json.loads(record) for record in records]


def clear_history(user_id, session_id, access_group):

    key = session_key(
        user_id,
        session_id,
        access_group
    )

    return client.delete(key)


def get_session_ttl(user_id, session_id, access_group):

    key = session_key(
        user_id,
        session_id,
        access_group
    )

    return client.ttl(key)
