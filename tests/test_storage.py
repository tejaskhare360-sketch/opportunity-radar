import sqlite3
from concurrent.futures import ThreadPoolExecutor

from core.deduplicator import filter_new
from core.models import Opportunity
from core.storage import Storage


def item(link="https://example.org/event/"):
    return Opportunity("Event", "Organizer", link, "devpost", "2025-01-01T00:00:00")


def test_legacy_migration_preserves_data_and_keys(tmp_path):
    path = tmp_path / "legacy.db"
    original = item()

    with sqlite3.connect(path) as conn:
        conn.execute("""CREATE TABLE opportunities (
            dedup_key TEXT PRIMARY KEY, title TEXT NOT NULL, organizer TEXT,
            link TEXT NOT NULL, source TEXT NOT NULL, date_found TEXT NOT NULL)""")
        conn.execute("INSERT INTO opportunities VALUES (?, ?, ?, ?, ?, ?)", (
            original.dedup_key, original.title, original.organizer,
            original.link, original.source, original.date_found,
        ))

    storage = Storage(path)
    try:
        migrated = storage.get_opportunity(original.id)

        assert migrated is not None
        assert migrated.id == original.id
        assert migrated.dedup_key == original.dedup_key
        assert migrated.title == original.title
        assert migrated.organizer == original.organizer
        assert migrated.link == original.link
        assert migrated.source == original.source
        assert migrated.date_found == original.date_found
        assert migrated.opportunity_type == "hackathon"

        assert storage.set_saved(original.id, True).saved is True
        assert filter_new([item("https://example.org/event")], storage) == []
    finally:
        storage.close()

    reopened = Storage(path)
    try:
        assert reopened.get_opportunity(original.id).saved is True
        assert reopened.list_opportunities(saved=True)[0].id == original.id
        assert reopened.all()[0][0] == original.title
    finally:
        reopened.close()


def test_atomic_deduplication_and_search(tmp_path):
    storage = Storage(tmp_path / "test.db")
    try:
        with ThreadPoolExecutor(max_workers=4) as executor:
            inserted = list(executor.map(lambda _: storage.insert_if_new(item()), range(8)))

        assert sum(inserted) == 1
        assert len(storage.list_opportunities(search="organizer", source="devpost")) == 1
        assert storage.list_opportunities(source="other") == []
        assert storage.set_saved("missing", True) is None
    finally:
        storage.close()


def test_job_lifecycle(tmp_path):
    storage = Storage(tmp_path / "jobs.db")
    try:
        job = storage.create_job(["devpost"])
        assert job.status == "queued" and job.created_at
        assert storage.start_job(job.id)
        assert not storage.start_job(job.id)

        storage.finish_job(job.id, found_count=3, new_count=2, error="source failed")

        stored = storage.get_job(job.id)
        assert stored.status == "failed"
        assert stored.started_at and stored.finished_at
        assert stored.error == "source failed"
        assert (stored.found_count, stored.new_count) == (3, 2)
        assert storage.list_jobs() == [stored]
    finally:
        storage.close()