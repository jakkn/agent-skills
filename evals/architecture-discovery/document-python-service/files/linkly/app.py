"""Composition root: the one place that wires the parts together."""
from linkly import config
from linkly.cache import LRUCache
from linkly.core.shortener import LinkService
from linkly.events import ClickQueue
from linkly.storage.repo import LinkRepository
from linkly.worker import ClickWorker


def build(settings: config.Settings | None = None):
    settings = settings or config.load()
    repo = LinkRepository(settings.db_path)
    clicks = ClickQueue()
    service = LinkService(repo, LRUCache(settings.cache_size), clicks, settings.code_salt)
    worker = ClickWorker(clicks, repo, settings.click_batch_size, settings.click_flush_seconds)
    return settings, service, worker
