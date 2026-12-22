import pytest

from core.deduplicator import filter_new
from core.storage import Storage
from scrapers.mlh import MlhScraper


HTML = """
<section><h2>Sponsored</h2>
  <a itemType="https://schema.org/Event" href="https://example.org/sponsor">
    <h4>Sponsored event</h4>
  </a>
</section>
<section><h2>Upcoming Events</h2><div>
  <a itemScope="" itemType="https://schema.org/Event" href="https://example.org/event?utm_source=mlh">
    <meta itemProp="url" content="https://example.org/event" />
    <h4>Build &amp; Learn</h4>
  </a>
  <a itemType="https://schema.org/Event" href="/events/next?utm_campaign=events">
    <h4>Next <span>Hackathon</span></h4>
  </a>
  <a itemType="https://schema.org/Event" href="/events/missing-title"></a>
</div></section>
<section><h2>Past Events</h2>
  <a itemType="https://schema.org/Event" href="https://example.org/past"><h4>Past</h4></a>
</section>
"""


class Response:
    text = HTML

    def raise_for_status(self):
        pass


def test_parses_only_upcoming_events(monkeypatch, tmp_path):
    monkeypatch.setattr("scrapers.mlh.httpx.get", lambda *args, **kwargs: Response())
    items = MlhScraper(raise_on_error=True).fetch_opportunities()
    assert [(item.title, item.link, item.source) for item in items] == [
        ("Build & Learn", "https://example.org/event", "mlh"),
        ("Next Hackathon", "https://www.mlh.com/events/next", "mlh"),
    ]
    storage = Storage(tmp_path / "mlh.db")
    try:
        assert len(filter_new(items, storage)) == 2
        assert filter_new(MlhScraper().fetch_opportunities(), storage) == []
    finally:
        storage.close()


def test_fetch_failure_respects_error_mode(monkeypatch):
    def unavailable(*args, **kwargs):
        raise RuntimeError("offline")

    monkeypatch.setattr("scrapers.mlh.httpx.get", unavailable)
    assert MlhScraper().fetch_opportunities() == []
    with pytest.raises(RuntimeError, match="MLH fetch failed: offline"):
        MlhScraper(raise_on_error=True).fetch_opportunities()


def test_registry_keeps_both_sources():
    from backend.app.services.pipeline import SCRAPER_REGISTRY
    from scrapers.devpost import DevpostScraper

    assert isinstance(SCRAPER_REGISTRY["devpost"](), DevpostScraper)
    assert isinstance(SCRAPER_REGISTRY["mlh"](), MlhScraper)
