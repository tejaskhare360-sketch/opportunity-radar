"""CLI entry point. Run once with python main.py or continuously with --loop."""
import argparse
import sys
import time

from backend.app.config import CONFIG_PATH, load_config
from backend.app.services.pipeline import SCRAPER_REGISTRY, run_pipeline
from core.notifier import notify_new_opportunity
from core.storage import Storage


def run_once(config: dict) -> None:
    storage = Storage()
    try:
        result = run_pipeline(config.get("active_sources", []), storage, registry=SCRAPER_REGISTRY)
        if result.job.error:
            print(f"[main] job {result.job.id} failed: {result.job.error}")
        for item in result.new_items:
            notify_new_opportunity(item)
        print(f"[main] run complete -- {len(result.new_items)} new opportunit"
              f"{'y' if len(result.new_items) == 1 else 'ies'} found")
    finally:
        storage.close()


def run_loop(config: dict) -> None:
    interval_seconds = config.get("check_interval_hours", 3) * 3600
    if interval_seconds <= 0:
        raise ValueError("check_interval_hours must be positive")
    print(f"[main] starting loop, checking every {interval_seconds}s. Ctrl+C to stop.")
    while True:
        run_once(config)
        time.sleep(interval_seconds)


def main():
    parser = argparse.ArgumentParser(description="Opportunity Radar")
    parser.add_argument("--loop", action="store_true", help="Run continuously on the configured interval")
    args = parser.parse_args()
    config = load_config()
    if args.loop:
        run_loop(config)
    else:
        run_once(config)


if __name__ == "__main__":
    sys.exit(main() or 0)
