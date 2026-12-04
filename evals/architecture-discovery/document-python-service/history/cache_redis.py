"""Redis-backed cache for code -> target URL."""
import redis


class RedisCache:
    def __init__(self, url: str, ttl_seconds: int = 86400):
        self._r = redis.Redis.from_url(url)
        self._ttl = ttl_seconds

    def get(self, key: str) -> str | None:
        v = self._r.get(f"link:{key}")
        return v.decode() if v is not None else None

    def put(self, key: str, value: str) -> None:
        self._r.set(f"link:{key}", value, ex=self._ttl)
