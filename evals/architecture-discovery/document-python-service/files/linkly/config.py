"""Settings come only from environment variables, read once at startup."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    db_path: str
    base_url: str
    code_salt: int
    cache_size: int
    click_batch_size: int
    click_flush_seconds: float


def load() -> Settings:
    return Settings(
        db_path=os.environ.get("LINKLY_DB", "linkly.db"),
        base_url=os.environ.get("LINKLY_BASE_URL", "http://localhost:8080"),
        code_salt=int(os.environ.get("LINKLY_CODE_SALT", "7919")),
        cache_size=int(os.environ.get("LINKLY_CACHE_SIZE", "10000")),
        click_batch_size=int(os.environ.get("LINKLY_CLICK_BATCH", "100")),
        click_flush_seconds=float(os.environ.get("LINKLY_CLICK_FLUSH", "2.0")),
    )
