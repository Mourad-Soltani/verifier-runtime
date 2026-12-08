-- Gold-set schema (physically isolated from training DB).
-- ADR-0008.

CREATE TABLE gold_examples (
    id TEXT PRIMARY KEY,
    claim TEXT NOT NULL,
    label TEXT NOT NULL,
    adjudicator_id TEXT NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE canary_examples (
    id TEXT PRIMARY KEY,
    claim TEXT NOT NULL,
    known_answer TEXT NOT NULL,
    injected_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- No foreign keys to any training database.
