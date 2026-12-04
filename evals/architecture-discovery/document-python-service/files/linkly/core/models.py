from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Link:
    id: int
    code: str
    target_url: str
    created_at: datetime


@dataclass(frozen=True)
class ClickEvent:
    code: str
    at: datetime
    referrer: str | None
    user_agent: str | None


@dataclass(frozen=True)
class LinkStats:
    code: str
    target_url: str
    clicks: int
    last_click_at: datetime | None
