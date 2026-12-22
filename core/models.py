"""
Core data model shared by every scraper.

Every scraper must normalize whatever it finds into this single shape.
This is the seam that keeps scrapers, storage, and notifications decoupled --
add a new site by writing a new scraper that returns a list of these.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
from uuid import NAMESPACE_URL, uuid5


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat()


def opportunity_id(dedup_key: str) -> str:
    """Stable across databases and migrations for the same deduplication key."""
    return str(uuid5(NAMESPACE_URL, f"opportunity-radar:{dedup_key}"))


@dataclass
class Opportunity:
    title: str
    organizer: str      # company / host / organizer name
    link: str            # canonical URL to the opportunity
    source: str          # e.g. "devpost", "unstop"
    date_found: str = ""  # ISO timestamp, filled in automatically if blank
    saved: bool = False
    opportunity_type: str | None = None
    attendance_mode: str | None = None
    location: str | None = None
    deadline: str | None = None  # ISO calendar date when supplied by the source

    def __post_init__(self):
        if not self.date_found:
            self.date_found = utc_now()

    @property
    def id(self) -> str:
        return opportunity_id(self.dedup_key)

    @property
    def dedup_key(self) -> str:
        """
        Stable hash used to detect duplicates.
        Uses source + normalized link (not title -- titles get formatted
        inconsistently run to run, links are the reliable identity).
        """
        normalized_link = self.link.strip().rstrip("/").lower()
        raw = f"{self.source}:{normalized_link}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class ScrapeJob:
    id: str
    status: str
    sources: list[str]
    created_at: str
    started_at: str | None = None
    finished_at: str | None = None
    error: str | None = None
    found_count: int = 0
    new_count: int = 0
