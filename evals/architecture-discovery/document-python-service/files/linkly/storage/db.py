"""SQLite connection and schema migrations.

Migrations are append-only: never edit an applied entry, add a new one.
"""
import sqlite3
import threading

MIGRATIONS = [
    """CREATE TABLE links (
        id INTEGER PRIMARY KEY,
        code TEXT NOT NULL UNIQUE,
        target_url TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE clicks (
        code TEXT NOT NULL REFERENCES links(code),
        at TEXT NOT NULL,
        referrer TEXT,
        user_agent TEXT
    )""",
    "CREATE INDEX clicks_code ON clicks(code)",
    "CREATE TABLE id_seq (next INTEGER NOT NULL); INSERT INTO id_seq VALUES (1)",
]

_local = threading.local()


def connect(path: str) -> sqlite3.Connection:
    """One connection per thread; SQLite connections can't be shared."""
    conn = getattr(_local, "conn", None)
    if conn is None:
        conn = sqlite3.connect(path)
        conn.execute("PRAGMA journal_mode=WAL")
        _local.conn = conn
    return conn


def migrate(path: str) -> int:
    conn = connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS schema_version (v INTEGER NOT NULL)")
    row = conn.execute("SELECT MAX(v) FROM schema_version").fetchone()
    current = row[0] or 0
    for i, sql in enumerate(MIGRATIONS[current:], start=current + 1):
        conn.executescript(sql)
        conn.execute("INSERT INTO schema_version VALUES (?)", (i,))
    conn.commit()
    return len(MIGRATIONS) - current
