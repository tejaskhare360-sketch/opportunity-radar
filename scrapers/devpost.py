"""
Devpost scraper.

Devpost exposes a public JSON endpoint used by their own search page:
    https://devpost.com/api/hackathons?status[]=open

This is NOT an official/documented API, so treat it as "public but
unofficial" -- it could change without notice. If this breaks, view
https://devpost.com/hackathons in a browser, open dev tools -> Network,
and see what URL the page itself calls; update BASE_URL accordingly.

Because this returns JSON directly, no HTML parsing / BeautifulSoup is
needed for this source -- it's the easiest possible first scraper.
"""
import httpx
from datetime import datetime
import re
from typing import List
from scrapers.base import BaseScraper
from core.models import Opportunity

BASE_URL = "https://devpost.com/api/hackathons"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}


def _submission_deadline(value: str | None) -> str | None:
    """Devpost displays a date range, often with the year only at the end."""
    if not isinstance(value, str):
        return None
    end = re.split(r"\s+[-–—]\s+", value.strip())[-1]
    match = re.fullmatch(r"(?:([A-Za-z]+)\s+)?(\d{1,2}),\s*(\d{4})", end)
    if not match:
        return None
    month = match.group(1) or (value.split() or [""])[0]
    for month_format in ("%b", "%B"):
        try:
            return datetime.strptime(f"{month} {match.group(2)} {match.group(3)}",
                                     f"{month_format} %d %Y").date().isoformat()
        except ValueError:
            pass
    return None


def _attendance(location: dict) -> tuple[str | None, str | None]:
    name = location.get("location")
    name = name.strip() if isinstance(name, str) else None
    icon = location.get("icon")
    if name and name.casefold() == "online":
        return "online", None
    if icon == "globe":
        return "online", name
    if icon == "map-marker-alt":
        return "offline", name
    return None, name


class DevpostScraper(BaseScraper):
    source_name = "devpost"

    def __init__(self, max_results: int | None = None, timeout: float = 15.0,
                 raise_on_error: bool = False, *, page_size: int = 20):
        if page_size < 1 or (max_results is not None and max_results < 1):
            raise ValueError("page_size and max_results must be positive")
        self.max_results = max_results
        self.page_size = min(page_size, max_results) if max_results is not None else page_size
        self.timeout = timeout
        self.raise_on_error = raise_on_error

    def fetch_opportunities(self) -> List[Opportunity]:
        opportunities = []
        page = 1
        previous_page = None
        while True:
            params = {"status[]": "open", "per_page": self.page_size, "page": page}
            try:
                response = httpx.get(
                    BASE_URL, params=params, headers=HEADERS, timeout=self.timeout
                )
                response.raise_for_status()
                data = response.json()
            except Exception as e:
                print(f"[devpost] fetch failed on page {page}: {e}")
                if self.raise_on_error:
                    raise RuntimeError(f"Devpost fetch failed: {e}") from e
                return opportunities

            hackathons = data.get("hackathons", [])
            if not hackathons or hackathons == previous_page:
                break
            previous_page = hackathons
            for h in hackathons:
                try:
                    title = h.get("title", "").strip()
                    link = h.get("url", "").strip()
                    location_data = h.get("displayed_location")
                    location_data = location_data if isinstance(location_data, dict) else {}
                    organizer = (
                        h.get("organization_name")
                        or location_data.get("location", "")
                        or "Devpost"
                    )
                    if not title or not link:
                        continue
                    mode, location = _attendance(location_data)
                    opportunities.append(
                        Opportunity(
                            title=title,
                            organizer=organizer,
                            link=link,
                            source=self.source_name,
                            opportunity_type="hackathon",
                            attendance_mode=mode,
                            location=location,
                            deadline=_submission_deadline(h.get("submission_period_dates")),
                        )
                    )
                    if self.max_results is not None and len(opportunities) >= self.max_results:
                        return opportunities
                except Exception as e:
                    print(f"[devpost] skipping malformed entry: {e}")
                    continue

            meta = data.get("meta") or {}
            total = meta.get("total_count")
            per_page = meta.get("per_page")
            if not isinstance(per_page, int) or per_page < 1:
                per_page = self.page_size
            if isinstance(total, int) and total >= 0:
                if page * per_page >= total:
                    break
            elif len(hackathons) < per_page:
                break
            page += 1

        return opportunities
