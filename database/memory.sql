CREATE SCHEMA IF NOT EXISTS memory;

CREATE TABLE IF NOT EXISTS memory.user_memories (

    id BIGSERIAL PRIMARY KEY,

    user_id TEXT NOT NULL,

    access_group TEXT NOT NULL,

    session_id TEXT NOT NULL,

    memory_type TEXT NOT NULL
        CHECK (memory_type IN ('issue', 'preference')),

    summary TEXT NOT NULL,

    created_at TIMESTAMPTZ DEFAULT NOW(),

    updated_at TIMESTAMPTZ DEFAULT NOW(),

    expires_at TIMESTAMPTZ NOT NULL,

    UNIQUE(user_id, access_group, session_id, memory_type)
);

CREATE INDEX IF NOT EXISTS idx_user_memory
ON memory.user_memories(
    user_id,
    access_group,
    updated_at DESC
);

CREATE INDEX IF NOT EXISTS idx_memory_expiry
ON memory.user_memories(expires_at);
