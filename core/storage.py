"""SQLAlchemy repository with the original Storage API retained for CLI callers."""
import json
from datetime import date
from pathlib import Path
from uuid import uuid4

from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError

from core.database import DB_PATH, database_url, initialize_database, make_engine, sqlite_url
from core.db_schema import opportunities, scrape_jobs
from core.models import Opportunity, ScrapeJob, utc_now


def _opportunity(row) -> Opportunity | None:
    if row is None:
        return None
    return Opportunity(
        title=row["title"], organizer=row["organizer"] or "", link=row["link"],
        source=row["source"], date_found=row["date_found"], saved=bool(row["saved"]),
        opportunity_type=row["opportunity_type"], attendance_mode=row["attendance_mode"],
        location=row["location"], deadline=row["deadline"],
    )


def _job(row) -> ScrapeJob | None:
    if row is None:
        return None
    values = dict(row)
    values["sources"] = json.loads(values["sources"])
    return ScrapeJob(**values)


class Storage:
    def __init__(self, db_path: Path | None = None, *, database_url_override=None):
        url = sqlite_url(db_path) if db_path is not None else (
            database_url_override or database_url()
        )
        self.engine = make_engine(url)
        try:
            initialize_database(self.engine)
        except Exception:
            self.engine.dispose()
            raise

    def is_new(self, opportunity: Opportunity) -> bool:
        with self.engine.connect() as conn:
            return conn.execute(select(opportunities.c.dedup_key).where(
                opportunities.c.dedup_key == opportunity.dedup_key
            )).first() is None

    def insert_if_new(self, opportunity: Opportunity) -> bool:
        try:
            with self.engine.begin() as conn:
                conn.execute(opportunities.insert().values(
                    dedup_key=opportunity.dedup_key, id=opportunity.id,
                    title=opportunity.title, organizer=opportunity.organizer,
                    link=opportunity.link, source=opportunity.source,
                    date_found=opportunity.date_found, saved=opportunity.saved,
                    opportunity_type=opportunity.opportunity_type,
                    attendance_mode=opportunity.attendance_mode,
                    location=opportunity.location, deadline=opportunity.deadline,
                ))
            return True
        except IntegrityError:
            if not self.is_new(opportunity):
                # Refresh source metadata without changing bookmarks, identity or date found.
                details = {name: getattr(opportunity, name) for name in (
                    "opportunity_type", "attendance_mode", "location", "deadline"
                ) if getattr(opportunity, name) is not None}
                if details:
                    with self.engine.begin() as conn:
                        conn.execute(opportunities.update().where(
                            opportunities.c.dedup_key == opportunity.dedup_key
                        ).values(**details))
                return False
            raise

    def save(self, opportunity: Opportunity) -> None:
        self.insert_if_new(opportunity)

    def list_opportunities(self, *, source=None, saved=None, search=None,
                           opportunity_type=None, attendance_mode=None, location=None,
                           deadline_from: date | None = None, deadline_to: date | None = None,
                           limit=50, offset=0) -> list[Opportunity]:
        statement = select(opportunities)
        if source is not None:
            statement = statement.where(opportunities.c.source == source)
        if saved is not None:
            statement = statement.where(opportunities.c.saved == saved)
        if opportunity_type is not None:
            statement = statement.where(opportunities.c.opportunity_type == opportunity_type.lower())
        if attendance_mode is not None:
            statement = statement.where(opportunities.c.attendance_mode == attendance_mode.lower())
        if location:
            statement = statement.where(func.lower(opportunities.c.location).contains(
                location.strip().lower(), autoescape=True
            ))
        if deadline_from:
            statement = statement.where(opportunities.c.deadline >= deadline_from.isoformat())
        if deadline_to:
            statement = statement.where(opportunities.c.deadline <= deadline_to.isoformat())
        if search:
            pattern = "%" + search.lower() + "%"
            statement = statement.where(
                func.lower(opportunities.c.title).like(pattern)
                | func.lower(func.coalesce(opportunities.c.organizer, "")).like(pattern)
            )
        statement = statement.order_by(
            opportunities.c.date_found.desc(), opportunities.c.id
        ).limit(limit).offset(offset)
        with self.engine.connect() as conn:
            return [_opportunity(row) for row in conn.execute(statement).mappings()]

    def get_opportunity(self, opportunity_id: str) -> Opportunity | None:
        with self.engine.connect() as conn:
            row = conn.execute(select(opportunities).where(
                opportunities.c.id == opportunity_id
            )).mappings().first()
            return _opportunity(row)

    def set_saved(self, opportunity_id: str, saved: bool) -> Opportunity | None:
        with self.engine.begin() as conn:
            conn.execute(opportunities.update().where(
                opportunities.c.id == opportunity_id
            ).values(saved=saved))
            row = conn.execute(select(opportunities).where(
                opportunities.c.id == opportunity_id
            )).mappings().first()
            return _opportunity(row)

    def all(self):
        # Preserve the tuple format of the original method.
        with self.engine.connect() as conn:
            return [tuple(row) for row in conn.execute(select(
                opportunities.c.title, opportunities.c.organizer, opportunities.c.link,
                opportunities.c.source, opportunities.c.date_found
            ).order_by(opportunities.c.date_found.desc()))]

    def create_job(self, sources: list[str]) -> ScrapeJob:
        job = ScrapeJob(id=str(uuid4()), status="queued", sources=list(sources), created_at=utc_now())
        with self.engine.begin() as conn:
            conn.execute(scrape_jobs.insert().values(
                **{**vars(job), "sources": json.dumps(job.sources)}
            ))
        return job

    def start_job(self, job_id: str) -> bool:
        with self.engine.begin() as conn:
            result = conn.execute(scrape_jobs.update().where(and_(
                scrape_jobs.c.id == job_id, scrape_jobs.c.status == "queued"
            )).values(status="running", started_at=utc_now()))
            return result.rowcount == 1

    def finish_job(self, job_id: str, *, found_count: int, new_count: int,
                   error: str | None = None) -> None:
        with self.engine.begin() as conn:
            conn.execute(scrape_jobs.update().where(and_(
                scrape_jobs.c.id == job_id, scrape_jobs.c.status == "running"
            )).values(status="failed" if error else "succeeded", finished_at=utc_now(),
                      found_count=found_count, new_count=new_count, error=error))

    def get_job(self, job_id: str) -> ScrapeJob | None:
        with self.engine.connect() as conn:
            return _job(conn.execute(select(scrape_jobs).where(
                scrape_jobs.c.id == job_id
            )).mappings().first())

    def list_jobs(self, *, limit=50, offset=0) -> list[ScrapeJob]:
        with self.engine.connect() as conn:
            return [_job(row) for row in conn.execute(select(scrape_jobs).order_by(
                scrape_jobs.c.created_at.desc(), scrape_jobs.c.id
            ).limit(limit).offset(offset)).mappings()]

    def close(self):
        self.engine.dispose()
