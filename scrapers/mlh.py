"""Read upcoming hackathons from the public MLH season schedule."""
from html.parser import HTMLParser
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import httpx

from core.models import Opportunity
from scrapers.base import BaseScraper

EVENTS_URL = "https://mlh.io/events"
MLH_ORIGIN = "https://www.mlh.com/"


def _event_url(value: str) -> str:
    parts = urlsplit(urljoin(MLH_ORIGIN, value.strip()))
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return ""
    query = urlencode([(key, val) for key, val in parse_qsl(parts.query, keep_blank_values=True)
                       if not key.lower().startswith("utm_")])
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, ""))


class _UpcomingEventsParser(HTMLParser):
    """Extract schema.org Event cards in the Upcoming Events section."""

    def __init__(self):
        super().__init__()
        self.events = []
        self.sections = []
        self.heading = None
        self.event = None
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section":
            self.sections.append(False)
        elif tag == "h2" and self.sections:
            self.heading = []
        elif (tag == "a" and self.sections and self.sections[-1]
              and attrs.get("itemtype", "").rstrip("/").endswith("/Event")):
            self.event = {"link": attrs.get("href") or "", "title": [], "details": {}}
        elif self.event is not None:
            if tag == "meta" and attrs.get("itemprop") == "url" and attrs.get("content"):
                self.event["link"] = attrs["content"]
            elif tag == "meta" and attrs.get("itemprop") in (
                "eventattendancemode", "addresslocality", "addressregion", "addresscountry"
            ) and attrs.get("content"):
                self.event["details"][attrs["itemprop"]] = attrs["content"]
            elif tag == "h4":
                self.in_title = True

    def handle_data(self, data):
        if self.heading is not None:
            self.heading.append(data)
        if self.in_title and self.event is not None:
            self.event["title"].append(data)

    def handle_endtag(self, tag):
        if tag == "h2" and self.heading is not None:
            self.sections[-1] = "".join(self.heading).strip().casefold() == "upcoming events"
            self.heading = None
        elif tag == "h4":
            self.in_title = False
        elif tag == "a" and self.event is not None:
            self.events.append(self.event)
            self.event = None
            self.in_title = False
        elif tag == "section" and self.sections:
            self.sections.pop()


class MlhScraper(BaseScraper):
    source_name = "mlh"

    def __init__(self, timeout: float = 15.0, raise_on_error: bool = False):
        self.timeout = timeout
        self.raise_on_error = raise_on_error

    def fetch_opportunities(self) -> list[Opportunity]:
        try:
            response = httpx.get(EVENTS_URL, follow_redirects=True, timeout=self.timeout)
            response.raise_for_status()
            parser = _UpcomingEventsParser()
            parser.feed(response.text)
            parser.close()
        except Exception as exc:
            print(f"[mlh] fetch failed: {exc}")
            if self.raise_on_error:
                raise RuntimeError(f"MLH fetch failed: {exc}") from exc
            return []

        opportunities = []
        for event in parser.events:
            title = "".join(event["title"]).strip()
            link = _event_url(event["link"]) if event["link"].strip() else ""
            if title and link:
                details = event["details"]
                mode = {
                    "OnlineEventAttendanceMode": "online",
                    "OfflineEventAttendanceMode": "offline",
                    "MixedEventAttendanceMode": "hybrid",
                }.get(details.get("eventattendancemode", "").rsplit("/", 1)[-1])
                location = ", ".join(dict.fromkeys(
                    details[key] for key in ("addresslocality", "addressregion", "addresscountry")
                    if details.get(key)
                )) or None
                opportunities.append(Opportunity(
                    title=title, organizer="Major League Hacking", link=link,
                    source=self.source_name, opportunity_type="hackathon",
                    attendance_mode=mode, location=location,
                ))
        return opportunities
