from datetime import datetime, timezone
from urllib.parse import urlparse

from linkly.cache import LRUCache
from linkly.core import codes
from linkly.core.models import ClickEvent, Link, LinkStats
from linkly.events import ClickQueue
from linkly.storage.repo import LinkRepository


class InvalidURL(ValueError):
    pass


class NotFound(LookupError):
    pass


class LinkService:
    """The only entry point to links for the API and the CLI."""

    def __init__(self, repo: LinkRepository, cache: LRUCache, clicks: ClickQueue, salt: int):
        self._repo = repo
        self._cache = cache
        self._clicks = clicks
        self._salt = salt

    def shorten(self, url: str) -> Link:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise InvalidURL(url)
        link_id = self._repo.reserve_id()
        code = codes.encode(link_id, self._salt)
        link = self._repo.insert(link_id, code, url)
        self._cache.put(code, url)
        return link

    def resolve(self, code: str, referrer: str | None = None, user_agent: str | None = None) -> str:
        """Hot path: cache first, DB only on miss, click recording is async."""
        if not codes.is_valid(code):
            raise NotFound(code)
        url = self._cache.get(code)
        if url is None:
            link = self._repo.get_by_code(code)
            if link is None:
                raise NotFound(code)
            url = link.target_url
            self._cache.put(code, url)
        self._clicks.put(ClickEvent(code, datetime.now(timezone.utc), referrer, user_agent))
        return url

    def stats(self, code: str) -> LinkStats:
        stats = self._repo.stats(code)
        if stats is None:
            raise NotFound(code)
        return stats
