-- The workbench's own database (CUSTOMER_DATABASE_URL), never the console's. Applied by
-- `app/py -m book2tree_app.db_init`; every statement is IF NOT EXISTS, so a second run changes nothing.
-- Removing a book deletes its sessions, its history and its messages with it (ON DELETE CASCADE).

-- A workbench book: a reviewed book copied for its owner. The last four columns are the rebuild's.
CREATE TABLE IF NOT EXISTS customer_books (
    uid TEXT PRIMARY KEY,
    dir_name TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    pages INT NOT NULL,
    link_hash TEXT UNIQUE NOT NULL,
    team_link_hash TEXT UNIQUE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    edits INT NOT NULL DEFAULT 0,
    built_seq INT NOT NULL DEFAULT 0,
    built_edits INT NOT NULL DEFAULT 0,
    build_error TEXT NOT NULL DEFAULT ''
);

-- A browser opened a book from the owner's link or the team link.
CREATE TABLE IF NOT EXISTS customer_sessions (
    token_hash TEXT PRIMARY KEY,
    book_uid TEXT NOT NULL REFERENCES customer_books ON DELETE CASCADE,
    author TEXT NOT NULL CHECK (author IN ('owner', 'team')),
    created_at TIMESTAMPTZ NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL
);

-- The history: every change, the owner's or our team's, one line each.
CREATE TABLE IF NOT EXISTS customer_changes (
    book_uid TEXT NOT NULL REFERENCES customer_books ON DELETE CASCADE,
    seq INT NOT NULL,
    author TEXT NOT NULL,
    kind TEXT NOT NULL,
    params JSONB NOT NULL,
    label TEXT NOT NULL,
    page TEXT NOT NULL DEFAULT '',
    item TEXT NOT NULL DEFAULT '',
    made TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL,
    undone_at TIMESTAMPTZ,
    failed TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (book_uid, seq)
);

-- Tell us: what an owner wrote to our team.
CREATE TABLE IF NOT EXISTS customer_messages (
    id TEXT PRIMARY KEY,
    book_uid TEXT NOT NULL REFERENCES customer_books ON DELETE CASCADE,
    person TEXT NOT NULL DEFAULT '',
    page TEXT NOT NULL DEFAULT '',
    text TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    answered_at TIMESTAMPTZ,
    note TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS customer_messages_book_time ON customer_messages (book_uid, created_at);

-- Attempts counted for a limit (wrong links, messages a day).
CREATE TABLE IF NOT EXISTS customer_attempts (
    kind TEXT NOT NULL,
    key TEXT NOT NULL,
    at TIMESTAMPTZ NOT NULL
);
CREATE INDEX IF NOT EXISTS customer_attempts_kind_key_at ON customer_attempts (kind, key, at);
