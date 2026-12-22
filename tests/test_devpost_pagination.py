import pytest

from core.models import Opportunity
from scrapers.devpost import DevpostScraper


class Response:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


def hackathon(number):
    return {"title": f"Event {number}", "url": f"https://example.org/{number}",
            "organization_name": "Organizer"}


def test_fetches_all_pages_using_metadata(monkeypatch):
    pages = {
        1: [hackathon(1), hackathon(2)],
        2: [hackathon(3), {"url": "https://example.org/invalid"}],
        3: [hackathon(4)],
    }
    requests = []

    def get(url, *, params, **kwargs):
        requests.append(params.copy())
        return Response({"hackathons": pages[params["page"]],
                         "meta": {"total_count": 5, "per_page": 2}})

    monkeypatch.setattr("scrapers.devpost.httpx.get", get)
    results = DevpostScraper(page_size=2).fetch_opportunities()
    assert [item.title for item in results] == ["Event 1", "Event 2", "Event 3", "Event 4"]
    assert [request["page"] for request in requests] == [1, 2, 3]
    assert all(request["per_page"] == 2 and request["status[]"] == "open" for request in requests)
    assert results[0].dedup_key == Opportunity(
        "Other title", "Other organizer", "https://example.org/1/", "devpost"
    ).dedup_key


def test_max_results_caps_across_pages(monkeypatch):
    pages = []

    def get(url, *, params, **kwargs):
        page = params["page"]
        pages.append(page)
        return Response({"hackathons": [hackathon(page * 2 - 1), hackathon(page * 2)],
                         "meta": {"total_count": 8, "per_page": 2}})

    monkeypatch.setattr("scrapers.devpost.httpx.get", get)
    results = DevpostScraper(max_results=3, page_size=2).fetch_opportunities()
    assert len(results) == 3
    assert pages == [1, 2]


def test_stops_without_metadata_on_short_or_repeated_page(monkeypatch):
    pages = []

    def get(url, *, params, **kwargs):
        pages.append(params["page"])
        return Response({"hackathons": [hackathon(1), hackathon(2)]})

    monkeypatch.setattr("scrapers.devpost.httpx.get", get)
    assert len(DevpostScraper(page_size=2).fetch_opportunities()) == 2
    assert pages == [1, 2]

    pages.clear()

    def short_page(url, *, params, **kwargs):
        pages.append(params["page"])
        return Response({"hackathons": [hackathon(1)]})

    monkeypatch.setattr("scrapers.devpost.httpx.get", short_page)
    assert len(DevpostScraper(page_size=2).fetch_opportunities()) == 1
    assert pages == [1]


def test_later_page_failure_respects_error_mode(monkeypatch):
    def get(url, *, params, **kwargs):
        if params["page"] == 2:
            raise RuntimeError("offline")
        return Response({"hackathons": [hackathon(1)],
                         "meta": {"total_count": 2, "per_page": 1}})

    monkeypatch.setattr("scrapers.devpost.httpx.get", get)
    assert len(DevpostScraper(page_size=1).fetch_opportunities()) == 1
    with pytest.raises(RuntimeError, match="Devpost fetch failed: offline"):
        DevpostScraper(page_size=1, raise_on_error=True).fetch_opportunities()
