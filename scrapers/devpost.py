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


class DevpostScraper(BaseScraper):
    source_name = "devpost"

    def __init__(self, max_results: int = 20, timeout: float = 15.0):
        self.max_results = max_results
        self.timeout = timeout

    def fetch_opportunities(self) -> List[Opportunity]:
        params = {"status[]": "open", "per_page": self.max_results}
        try:
            response = httpx.get(
                BASE_URL, params=params, headers=HEADERS, timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
        except Exception as e:
            print(f"[devpost] fetch failed: {e}")
            return []

        hackathons = data.get("hackathons", [])
        opportunities = []
        for h in hackathons:
            try:
                title = h.get("title", "").strip()
                link = h.get("url", "").strip()
                organizer = (
                    h.get("organization_name")
                    or h.get("displayed_location", {}).get("location", "")
                    or "Devpost"
                )
                if not title or not link:
                    continue
                opportunities.append(
                    Opportunity(
                        title=title,
                        organizer=organizer,
                        link=link,
                        source=self.source_name,
                    )
                )
            except Exception as e:
                print(f"[devpost] skipping malformed entry: {e}")
                continue

        return opportunities
