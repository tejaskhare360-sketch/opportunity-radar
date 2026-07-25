# Opportunity Radar

Local-first desktop app that checks opportunity sites (hackathons, internships,
jobs, scholarships) on a schedule, stores new listings in SQLite, and fires a
desktop notification when something new shows up. No cloud, no paid services.

## Status: small prototype (V1, single source)

Right now it has one working scraper (**Devpost**) wired through the full
pipeline: fetch → dedupe → store → notify. The architecture is built so
adding more sources later is just "write one more scraper class."

## Setup

```bash
cd opportunity-radar
python3 -m venv venv
source venv/bin/activate        # macOS/Linux
pip install -r requirements.txt
```

## Run once

```bash
python main.py
```

First run: fetches open hackathons from Devpost, saves them all as "new"
(since the DB is empty), and fires a notification for each.

Run it again immediately -- you should see `0 new`, since everything from
the first run is now in `data/opportunities.db`.

## Run continuously (checks every N hours)

Interval is set in `config/settings.yaml` (`check_interval_hours`, default 3):

```bash
python main.py --loop
```

Leave this running in a terminal, or set it up as a background/login item
later (launchd on macOS, Task Scheduler on Windows).

## Run tests

```bash
pytest
```

Tests use a saved sample API response, not a live network call, so they
stay fast and don't break just because Devpost is temporarily down.

## Project layout

```
opportunity-radar/
├── config/settings.yaml   # active sources + check interval
├── scrapers/
│   ├── base.py             # interface every scraper implements
│   └── devpost.py          # first working source
├── core/
│   ├── models.py            # Opportunity dataclass (shared shape)
│   ├── storage.py            # SQLite read/write
│   ├── deduplicator.py        # "which of these are new?"
│   └── notifier.py             # desktop notification (plyer, with fallback)
├── data/opportunities.db  # created on first run
├── tests/
└── main.py                # orchestrator: wires it all together
```

## Adding a new source (e.g. Unstop)

1. Create `scrapers/unstop.py`, subclass `BaseScraper`, implement
   `fetch_opportunities()` returning a list of `Opportunity` objects.
2. Import it in `main.py` and add one line to `SCRAPER_REGISTRY`.
3. Add `unstop` to `active_sources` in `config/settings.yaml`.

Nothing else needs to change -- storage, dedup, and notifications are
already source-agnostic.

## Known limitations (by design, for now)

- Devpost's JSON endpoint is public but **unofficial** -- it's what their
  own search page calls, not a documented API. If it silently starts
  returning 0 results, that's the first thing to check (see comment at
  the top of `scrapers/devpost.py` for how to find the current endpoint).
- No AI filtering, resume matching, Telegram/email notifications, or UI
  yet -- these are the planned V2 features and slot in as new pipeline
  stages without touching the scrapers.
- Sequential scraping only (no async) -- fine at this scale, worth
  revisiting once you have 5+ sources.
