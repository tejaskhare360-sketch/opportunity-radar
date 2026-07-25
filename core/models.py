"""
Core data model shared by every scraper.

Every scraper must normalize whatever it finds into this single shape.
This is the seam that keeps scrapers, storage, and notifications decoupled --
add a new site by writing a new scraper that returns a list of these.
"""
from dataclasses import dataclass
from datetime import datetime
import hashlib


@dataclass
class Opportunity:
    title: str
    organizer: str      # company / host / organizer name
    link: str            # canonical URL to the opportunity
    source: str          # e.g. "devpost", "unstop"
    date_found: str = ""  # ISO timestamp, filled in automatically if blank

    def __post_init__(self):
        if not self.date_found:
            self.date_found = datetime.utcnow().isoformat()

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
