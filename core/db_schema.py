"""SQLAlchemy Core schema shared by supported relational databases."""
from sqlalchemy import Boolean, Column, Index, Integer, MetaData, String, Table, Text, false

metadata = MetaData()

opportunities = Table(
    "opportunities", metadata,
    Column("dedup_key", String(64), primary_key=True),
    Column("id", String(36), nullable=False),
    Column("title", Text, nullable=False),
    Column("organizer", Text),
    Column("link", Text, nullable=False),
    Column("source", Text, nullable=False),
    Column("date_found", Text, nullable=False),
    Column("saved", Boolean, nullable=False, server_default=false()),
    Column("opportunity_type", Text),
    Column("attendance_mode", Text),
    Column("location", Text),
    Column("deadline", Text),
)
opportunity_id_index = Index("ux_opportunities_id", opportunities.c.id, unique=True)

scrape_jobs = Table(
    "scrape_jobs", metadata,
    Column("id", String(36), primary_key=True),
    Column("status", String(16), nullable=False),
    Column("sources", Text, nullable=False),
    Column("created_at", Text, nullable=False),
    Column("started_at", Text),
    Column("finished_at", Text),
    Column("error", Text),
    Column("found_count", Integer, nullable=False, server_default="0"),
    Column("new_count", Integer, nullable=False, server_default="0"),
)

schema_versions = Table(
    "schema_versions", metadata,
    Column("version", Integer, primary_key=True),
    Column("applied_at", Text, nullable=False),
)
