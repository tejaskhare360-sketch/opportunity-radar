"""
Opportunity Radar -- orchestrator.

Pipeline: scrapers -> dedup -> storage -> notify

Run once:
    python main.py

Run continuously on a schedule (every N hours, from config/settings.yaml):
    python main.py --loop
"""
import argparse
import sys
import time
from pathlib import Path

import yaml

from core.storage import Storage
from core.deduplicator import filter_new
from core.notifier import notify_new_opportunity

from scrapers.devpost import DevpostScraper

# Register every available scraper here. Adding a new source later means:
# 1. write scrapers/<site>.py implementing BaseScraper
# 2. import it and add one line below
SCRAPER_REGISTRY = {
    "devpost": DevpostScraper,
}

CONFIG_PATH = Path(__file__).resolve().parent / "config" / "settings.yaml"


def load_config() -> dict:
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


def run_once(config: dict) -> None:
    active_sources = config.get("active_sources", [])
    storage = Storage()

    total_new = 0
    for source_name in active_sources:
        scraper_cls = SCRAPER_REGISTRY.get(source_name)
        if scraper_cls is None:
            print(f"[main] no scraper registered for '{source_name}', skipping")
            continue

        print(f"[main] checking {source_name}...")
        scraper = scraper_cls()
        found = scraper.fetch_opportunities()
        print(f"[main] {source_name}: {len(found)} listing(s) fetched")

        new_items = filter_new(found, storage)
        print(f"[main] {source_name}: {len(new_items)} new")

        for item in new_items:
            notify_new_opportunity(item)
            total_new += 1

    storage.close()
    print(f"[main] run complete -- {total_new} new opportunit{'y' if total_new == 1 else 'ies'} found")


def run_loop(config: dict) -> None:
    interval_seconds = config.get("check_interval_hours", 3) * 3600
    print(f"[main] starting loop, checking every {config.get('check_interval_hours', 3)}h. Ctrl+C to stop.")
    while True:
        run_once(config)
        print(f"[main] sleeping for {interval_seconds}s...")
        time.sleep(interval_seconds)


def main():
    parser = argparse.ArgumentParser(description="Opportunity Radar")
    parser.add_argument(
        "--loop", action="store_true",
        help="Run continuously on the interval set in config/settings.yaml"
    )
    args = parser.parse_args()

    config = load_config()

    if args.loop:
        run_loop(config)
    else:
        run_once(config)


if __name__ == "__main__":
    sys.exit(main() or 0)
