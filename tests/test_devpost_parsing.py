"""
Tests the parsing logic in isolation from the network call, using a
saved sample of what the Devpost API returns. This is the pattern to
copy for every future scraper: test parse logic against a fixture, not
against the live site, so tests don't break just because Devpost is
slow or down.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scrapers.devpost import DevpostScraper

SAMPLE_RESPONSE = {
    "hackathons": [
        {
            "title": "Sample AI Hackathon",
            "url": "https://sample-ai-hackathon.devpost.com/",
            "organization_name": "Sample Org",
        },
        {
            # malformed entry -- missing title, should be skipped
            "url": "https://broken.devpost.com/",
            "organization_name": "Broken Org",
        },
    ]
}


def test_parses_valid_entries(monkeypatch):
    scraper = DevpostScraper()

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return SAMPLE_RESPONSE

    def fake_get(*args, **kwargs):
        return FakeResponse()

    monkeypatch.setattr("scrapers.devpost.httpx.get", fake_get)

    results = scraper.fetch_opportunities()
    assert len(results) == 1
    assert results[0].title == "Sample AI Hackathon"
    assert results[0].source == "devpost"


def test_dedup_key_is_stable():
    scraper = DevpostScraper()

    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return SAMPLE_RESPONSE

    import scrapers.devpost as devpost_module
    original_get = devpost_module.httpx.get
    devpost_module.httpx.get = lambda *a, **k: FakeResponse()
    try:
        results = scraper.fetch_opportunities()
    finally:
        devpost_module.httpx.get = original_get

    key1 = results[0].dedup_key
    key2 = results[0].dedup_key
    assert key1 == key2
