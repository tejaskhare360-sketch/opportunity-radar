"""
Every scraper implements this interface and nothing more. The orchestrator
(main.py) only ever calls fetch_opportunities() -- it doesn't know or care
whether a scraper hits a JSON endpoint, parses HTML, or drives a headless
browser. This is what makes "add a new site" a self-contained task.
"""
from abc import ABC, abstractmethod
from typing import List
from core.models import Opportunity


class BaseScraper(ABC):
    source_name: str = "unknown"

    @abstractmethod
    def fetch_opportunities(self) -> List[Opportunity]:
        """Return a list of Opportunity objects found right now."""
        raise NotImplementedError
