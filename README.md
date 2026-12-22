# Opportunity Radar

A full-stack platform that aggregates hackathons from Devpost and MLH into one searchable, filterable, and bookmarkable dashboard.

**Live Demo:** Deployed application

## Features

- **Multi-source aggregation** – Collects hackathon listings from Devpost and MLH.
- **Search and filters** – Find opportunities using relevant criteria.
- **Bookmarks** – Save opportunities for later.
- **Automated refresh** – Fetch updated opportunity listings through background jobs.
- **Activity tracking** – View refresh activity and job history.
- **Persistent storage** – Store collected opportunities and bookmarks using SQLite.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| Data Collection | Python web scrapers |
| Testing | Pytest |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |

## Architecture

```text
Devpost ──┐
          ├── Scrapers ── FastAPI Backend ── SQLite
MLH ──────┘                    │
                              │
                         React Frontend
                              │
                         Web Dashboard
```

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/tejaskhare360-sketch/opportunity-radar.git
cd opportunity-radar
```

### 2. Set up the backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn backend.app.main:app --reload
```

### 3. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Configure `VITE_API_BASE_URL` in the frontend environment to point to the backend URL.

## Testing

Run backend tests:

```bash
python -m pytest -q
```

## Project Status

The application is deployed with a React frontend and FastAPI backend. Opportunity collection currently supports Devpost and MLH.

<<<<<<< HEAD
---
**Built to make discovering hackathons simpler.**
=======
```bash
python main.py
python main.py --loop
```

Both entry points use `config/settings.yaml` for active sources. The CLI loop uses `check_interval_hours`. Only the CLI sends desktop notifications.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Application readiness |
| GET | `/api/opportunities` | List opportunities with optional `source`, `saved`, `search`, `limit`, and `offset` parameters |
| GET | `/api/opportunities/{id}` | Read an opportunity |
| PATCH | `/api/opportunities/{id}` | Set a bookmark with `{"saved": true}` or `{"saved": false}` |
| POST | `/api/refresh` | Start a refresh using configured sources and return the queued job |
| GET | `/api/jobs` | List jobs with optional `limit` and `offset` |
| GET | `/api/jobs/{id}` | Read status, timestamps, counts, and errors |

Refresh execution currently uses a FastAPI background task. Job history is persistent, but execution is not resumed after a process interruption. A separate worker and scheduled API refreshes are planned for a later phase.

## Storage and migration

The default database is `data/opportunities.db`. Set `RADAR_DATABASE_URL` to use a different SQLAlchemy database URL. PostgreSQL can use the same repository and pipeline interfaces once its driver and deployment migration process are configured.

On first startup the SQLite migration adds IDs and bookmark state to the legacy table, preserves existing keys and timestamps, and creates the jobs table. Back up the database before upgrading. IDs are deterministic UUIDs derived from the existing deduplication keys. Bookmarks currently represent one shared local state.

SQLAlchemy Core handles database operations. The pipeline depends on repository interfaces, so changing the database implementation does not require rewriting scraping or deduplication. Inserts rely on the unique deduplication key to prevent duplicate records during concurrent runs.

## Project structure

- `backend/app/` contains the API, shared configuration, and scraping pipeline.
- `core/` contains domain models, repository interfaces, database schema and migration, storage, deduplication, and desktop notifications.
- `scrapers/` contains the source interface and Devpost implementation.
- `main.py` provides the original CLI.
- `tests/` covers parsing, migration, persistence, pipeline, CLI, and API behavior.

Devpost uses an unofficial endpoint that may change. Fetch failures are recorded on the job. A source failure does not prevent other configured sources from running.

## Tests

```bash
python -m pytest
```

Tests use temporary databases and mocked source responses. They do not require a live Devpost connection.

## Scope

The frontend, a dedicated worker, AI matching, resume analysis, and advanced recommendations are outside this phase.
## Screenshots

### Dashboard
![dashboard](docs/images/dashboard.png)

### Bookmarks
![bookmark](docs/images/bookmark-dataset.png)
>>>>>>> 1c04eb7 (Add README screenshots)
