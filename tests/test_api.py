from fastapi.testclient import TestClient

from backend.app.config import Settings
from backend.app.main import create_app
from backend.app.services import pipeline
from core.models import Opportunity
from core.storage import Storage


class ExampleScraper:
    def fetch_opportunities(self):
        return [Opportunity("API Event", "Org", "https://example.org/api", "devpost")]


def test_api_refresh_listing_and_bookmarks(tmp_path, monkeypatch):
    monkeypatch.setitem(pipeline.SCRAPER_REGISTRY, "devpost", ExampleScraper)
    app = create_app(settings=Settings(), storage_factory=lambda: Storage(tmp_path / "api.db"))
    with TestClient(app) as client:
        assert client.get("/api/health").json() == {"status": "ok"}
        response = client.post("/api/refresh")
        assert response.status_code == 202
        job = client.get("/api/jobs/" + response.json()["id"]).json()
        assert job["status"] == "succeeded"
        assert job["new_count"] == 1
        assert len(client.get("/api/jobs").json()) == 1
        listings = client.get("/api/opportunities", params={"search": "API"}).json()
        assert len(listings) == 1 and listings[0]["saved"] is False
        key = listings[0]["id"]
        assert client.patch("/api/opportunities/" + key, json={"saved": True}).json()["saved"]
        assert len(client.get("/api/opportunities", params={"saved": True}).json()) == 1
        assert client.get("/api/opportunities/" + key).json()["id"] == key
        assert client.patch("/api/opportunities/" + key, json={"saved": False}).status_code == 200
        assert client.get("/api/opportunities/missing").status_code == 404
        assert client.get("/api/jobs/missing").status_code == 404
        assert client.get("/api/opportunities", params={"limit": 0}).status_code == 422
