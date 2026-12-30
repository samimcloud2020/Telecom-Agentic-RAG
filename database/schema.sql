CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS knowledge;

CREATE TABLE IF NOT EXISTS knowledge.documents (
    id BIGSERIAL PRIMARY KEY,
    file_name TEXT NOT NULL,
    file_path TEXT UNIQUE NOT NULL,
    file_hash TEXT NOT NULL,
    version INTEGER DEFAULT 1,
    access_group TEXT NOT NULL DEFAULT 'internal',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS knowledge.parent_chunks (
    id BIGSERIAL PRIMARY KEY,
    document_id BIGINT NOT NULL
        REFERENCES knowledge.documents(id)
        ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS knowledge.child_chunks (
    id BIGSERIAL PRIMARY KEY,
    parent_id BIGINT NOT NULL
        REFERENCES knowledge.parent_chunks(id)
        ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(1024) NOT NULL,
    metadata JSONB DEFAULT '{}',

    search_vector TSVECTOR
    GENERATED ALWAYS AS (
        to_tsvector('simple', content)
    ) STORED
);

CREATE INDEX IF NOT EXISTS idx_embedding
ON knowledge.child_chunks
USING hnsw (embedding vector_cosine_ops);

CREATE INDEX IF NOT EXISTS idx_fts
ON knowledge.child_chunks
USING GIN(search_vector);

CREATE INDEX IF NOT EXISTS idx_parent_id
ON knowledge.child_chunks(parent_id);

CREATE INDEX IF NOT EXISTS idx_document_id
ON knowledge.parent_chunks(document_id);

CREATE INDEX IF NOT EXISTS idx_file_hash
ON knowledge.documents(file_hash);
