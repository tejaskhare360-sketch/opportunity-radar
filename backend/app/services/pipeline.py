"""Synchronous scraping pipeline shared by the CLI and HTTP refresh tasks."""
from dataclasses import dataclass, field
from typing import Callable

from core.deduplicator import filter_new
from core.models import Opportunity, ScrapeJob
from core.repositories import PipelineRepository
from scrapers.base import BaseScraper
from scrapers.devpost import DevpostScraper
from scrapers.mlh import MlhScraper

# Job execution needs failures to be distinguishable from an empty result.
SCRAPER_REGISTRY: dict[str, Callable[[], BaseScraper]] = {
    "devpost": lambda: DevpostScraper(raise_on_error=True),
    "mlh": lambda: MlhScraper(raise_on_error=True),
}


@dataclass
class PipelineResult:
    job: ScrapeJob
    new_items: list[Opportunity] = field(default_factory=list)


def run_job(job_id: str, repository: PipelineRepository, *, registry=None) -> PipelineResult:
    registry = SCRAPER_REGISTRY if registry is None else registry
    job = repository.get_job(job_id)
    if job is None or not repository.start_job(job_id):
        raise ValueError("Job does not exist or has already started")

    found_count = 0
    new_items = []
    errors = []
    try:
        for source in job.sources:
            try:
                factory = registry.get(source)
                if factory is None:
                    raise ValueError(f"No scraper registered for '{source}'")
                print(f"[pipeline] checking {source}...")
                found = factory().fetch_opportunities()
                found_count += len(found)
                items = filter_new(found, repository)
                new_items.extend(items)
                print(f"[pipeline] {source}: {len(found)} fetched, {len(items)} new")
            except Exception as exc:
                errors.append(f"{source}: {exc}")
    except Exception as exc:
        errors.append(str(exc))
    repository.finish_job(
        job_id, found_count=found_count, new_count=len(new_items),
        error="; ".join(errors) if errors else None,
    )
    return PipelineResult(job=repository.get_job(job_id), new_items=new_items)


def run_pipeline(sources: list[str], repository: PipelineRepository, *, registry=None) -> PipelineResult:
    job = repository.create_job(sources)
    return run_job(job.id, repository, registry=registry)
