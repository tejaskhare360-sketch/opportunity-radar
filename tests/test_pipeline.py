from backend.app.services.pipeline import run_job, run_pipeline
from core.models import Opportunity
from core.storage import Storage
from scrapers.devpost import DevpostScraper


class ExampleScraper:
    def fetch_opportunities(self):
        return [
            Opportunity("Event", "Org", "https://example.org/event/", "devpost"),
            Opportunity("Duplicate", "Org", "https://example.org/event", "devpost"),
        ]


class FailingScraper:
    def fetch_opportunities(self):
        raise RuntimeError("unavailable")


def test_pipeline_deduplicates_across_runs(tmp_path):
    storage = Storage(tmp_path / "pipeline.db")
    registry = {"devpost": ExampleScraper}
    try:
        first = run_pipeline(["devpost"], storage, registry=registry)
        second = run_pipeline(["devpost"], storage, registry=registry)
        assert first.job.status == second.job.status == "succeeded"
        assert (first.job.found_count, first.job.new_count) == (2, 1)
        assert (second.job.found_count, second.job.new_count) == (2, 0)
        assert len(first.new_items) == 1
        assert len(storage.list_jobs()) == 2
    finally:
        storage.close()


def test_pipeline_records_failures_and_continues(tmp_path):
    storage = Storage(tmp_path / "failure.db")
    try:
        result = run_pipeline(["bad", "missing", "devpost"], storage, registry={
            "bad": FailingScraper, "devpost": ExampleScraper,
        })
        assert result.job.status == "failed"
        assert "unavailable" in result.job.error
        assert "No scraper registered" in result.job.error
        assert result.job.new_count == 1
        try:
            run_job(result.job.id, storage)
        except ValueError:
            pass
        else:
            raise AssertionError("A completed job must not run again")
    finally:
        storage.close()


def test_cli_uses_pipeline_and_notifies(tmp_path, monkeypatch):
    import main

    path = tmp_path / "cli.db"
    notified = []
    monkeypatch.setattr(main, "Storage", lambda: Storage(path))
    monkeypatch.setattr(main, "SCRAPER_REGISTRY", {"devpost": ExampleScraper})
    monkeypatch.setattr(main, "notify_new_opportunity", notified.append)
    main.run_once({"active_sources": ["devpost"]})
    main.run_once({"active_sources": ["devpost"]})
    assert len(notified) == 1
    storage = Storage(path)
    try:
        assert len(storage.list_jobs()) == 2
    finally:
        storage.close()


def test_devpost_failure_is_recorded_without_changing_default_behavior(tmp_path, monkeypatch):
    def unavailable(*args, **kwargs):
        raise RuntimeError("offline")

    monkeypatch.setattr("scrapers.devpost.httpx.get", unavailable)
    assert DevpostScraper().fetch_opportunities() == []
    storage = Storage(tmp_path / "offline.db")
    try:
        result = run_pipeline(["devpost"], storage)
        assert result.job.status == "failed"
        assert "offline" in result.job.error
        assert result.job.new_count == 0
    finally:
        storage.close()
