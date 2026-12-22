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

---
**Built to make discovering hackathons simpler.**
