"""Background thread that batches click events into the clicks table."""
import threading

from linkly.events import ClickQueue
from linkly.storage.repo import LinkRepository


class ClickWorker(threading.Thread):
    def __init__(self, clicks: ClickQueue, repo: LinkRepository, batch_size: int, flush_seconds: float):
        super().__init__(name="click-worker", daemon=True)
        self._clicks = clicks
        self._repo = repo
        self._batch_size = batch_size
        self._flush_seconds = flush_seconds
        self._stop = threading.Event()

    def run(self) -> None:
        while not self._stop.is_set():
            batch = self._clicks.drain(self._batch_size, self._flush_seconds)
            if batch:
                self._repo.insert_clicks(batch)

    def stop(self) -> None:
        self._stop.set()
        self.join(timeout=self._flush_seconds + 1)
        rest = self._clicks.drain(10_000, 0)
        if rest:
            self._repo.insert_clicks(rest)
