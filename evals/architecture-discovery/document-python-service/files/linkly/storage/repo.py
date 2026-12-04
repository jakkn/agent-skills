"""All SQL lives here. Nothing outside storage/ touches sqlite3."""
from datetime import datetime, timezone

from linkly.core.models import ClickEvent, Link, LinkStats
from linkly.storage.db import connect


class LinkRepository:
    def __init__(self, db_path: str):
        self._path = db_path

    def reserve_id(self) -> int:
        conn = connect(self._path)
        with conn:
            (n,) = conn.execute("SELECT next FROM id_seq").fetchone()
            conn.execute("UPDATE id_seq SET next = next + 1")
        return n

    def insert(self, link_id: int, code: str, url: str) -> Link:
        now = datetime.now(timezone.utc)
        conn = connect(self._path)
        with conn:
            conn.execute(
                "INSERT INTO links (id, code, target_url, created_at) VALUES (?, ?, ?, ?)",
                (link_id, code, url, now.isoformat()),
            )
        return Link(link_id, code, url, now)

    def get_by_code(self, code: str) -> Link | None:
        row = connect(self._path).execute(
            "SELECT id, code, target_url, created_at FROM links WHERE code = ?", (code,)
        ).fetchone()
        if row is None:
            return None
        return Link(row[0], row[1], row[2], datetime.fromisoformat(row[3]))

    def insert_clicks(self, events: list[ClickEvent]) -> None:
        conn = connect(self._path)
        with conn:
            conn.executemany(
                "INSERT INTO clicks (code, at, referrer, user_agent) VALUES (?, ?, ?, ?)",
                [(e.code, e.at.isoformat(), e.referrer, e.user_agent) for e in events],
            )

    def stats(self, code: str) -> LinkStats | None:
        row = connect(self._path).execute(
            """SELECT l.code, l.target_url, COUNT(c.code), MAX(c.at)
               FROM links l LEFT JOIN clicks c ON c.code = l.code
               WHERE l.code = ? GROUP BY l.code""",
            (code,),
        ).fetchone()
        if row is None:
            return None
        last = datetime.fromisoformat(row[3]) if row[3] else None
        return LinkStats(row[0], row[1], row[2], last)
