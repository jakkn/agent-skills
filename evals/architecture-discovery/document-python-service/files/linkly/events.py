"""Click events go through an in-memory queue so redirects never wait on SQLite.

Events still in the queue when the process dies are lost; click counts are
best-effort by design.
"""
import queue

from linkly.core.models import ClickEvent


class ClickQueue:
    def __init__(self, maxsize: int = 50_000):
        self._q: queue.Queue[ClickEvent] = queue.Queue(maxsize=maxsize)
        self.dropped = 0

    def put(self, event: ClickEvent) -> None:
        try:
            self._q.put_nowait(event)
        except queue.Full:
            self.dropped += 1  # never block the redirect

    def drain(self, max_items: int, timeout: float) -> list[ClickEvent]:
        items = []
        try:
            items.append(self._q.get(timeout=timeout))
            while len(items) < max_items:
                items.append(self._q.get_nowait())
        except queue.Empty:
            pass
        return items
