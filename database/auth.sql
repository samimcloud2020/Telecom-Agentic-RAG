CREATE SCHEMA IF NOT EXISTS auth;

CREATE TABLE IF NOT EXISTS auth.users (

    id BIGSERIAL PRIMARY KEY,

    username VARCHAR(100) UNIQUE NOT NULL,

    password_hash TEXT NOT NULL,

    access_group VARCHAR(100) NOT NULL
        DEFAULT 'subscriber',

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    token_version INTEGER NOT NULL DEFAULT 1,

    created_at TIMESTAMPTZ DEFAULT NOW()
);
