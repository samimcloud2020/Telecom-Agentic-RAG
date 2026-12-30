from fastapi import HTTPException
from redis.exceptions import RedisError

from memory.short_term import client


RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

return count
"""


def check_rate_limit(key, limit, window):

    try:

        count = client.eval(
            RATE_LIMIT_SCRIPT,
            1,
            f"rag:rate:{key}",
            window
        )

    except RedisError:

        raise HTTPException(
            status_code=503,
            detail="Rate limiting service unavailable"
        )

    if count > limit:

        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please retry later.",
            headers={"Retry-After": str(window)}
        )
