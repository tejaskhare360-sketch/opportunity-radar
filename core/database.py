"""Database creation and migration of the original SQLite schema."""
from pathlib import Path
import os

from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.engine import Engine, URL, make_url

from core.db_schema import metadata, opportunity_id_index, opportunities, schema_versions
from core.models import opportunity_id, utc_now

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "opportunities.db"


def sqlite_url(path: Path) -> URL:
    return URL.create("sqlite", database=str(path.resolve()))


def database_url() -> str | URL:
    return os.environ.get("RADAR_DATABASE_URL") or sqlite_url(DB_PATH)


def make_engine(url: str | URL) -> Engine:
    parsed = make_url(url)
    if parsed.get_backend_name() == "sqlite" and parsed.database not in (None, "", ":memory:"):
        Path(parsed.database).resolve().parent.mkdir(parents=True, exist_ok=True)
    options = {"connect_args": {"timeout": 30}} if parsed.get_backend_name() == "sqlite" else {}
    return create_engine(url, **options)


def initialize_database(engine: Engine) -> None:
    """Apply the additive legacy migration before the repository is used."""
    with engine.begin() as conn:
        if engine.dialect.name == "sqlite":
            # Serialize initializers, including simultaneous CLI and API startup.
            conn.exec_driver_sql("BEGIN IMMEDIATE")
            inspector = inspect(conn)
            if inspector.has_table("opportunities"):
                columns = {column["name"] for column in inspector.get_columns("opportunities")}
                if "id" not in columns:
                    conn.exec_driver_sql("ALTER TABLE opportunities ADD COLUMN id TEXT")
                if "saved" not in columns:
                    conn.exec_driver_sql(
                        "ALTER TABLE opportunities ADD COLUMN saved BOOLEAN NOT NULL DEFAULT 0"
                    )
                for name in ("opportunity_type", "attendance_mode", "location", "deadline"):
                    if name not in columns:
                        conn.exec_driver_sql(f"ALTER TABLE opportunities ADD COLUMN {name} TEXT")
                keys = conn.execute(
                    select(opportunities.c.dedup_key).where(opportunities.c.id.is_(None))
                ).scalars().all()
                for key in keys:
                    conn.execute(
                        opportunities.update().where(opportunities.c.dedup_key == key)
                        .values(id=opportunity_id(key))
                    )
            metadata.create_all(conn)
            opportunity_id_index.create(conn, checkfirst=True)
        else:
            # New databases use the portable schema. Other dialects need their
            # own migration implementation before importing a legacy database.
            metadata.create_all(conn)
        if conn.execute(select(schema_versions.c.version).where(
            schema_versions.c.version == 1
        )).first() is None:
            conn.execute(schema_versions.insert().values(version=1, applied_at=utc_now()))
        if conn.execute(select(schema_versions.c.version).where(
            schema_versions.c.version == 2
        )).first() is None:
            conn.execute(opportunities.update().where(
                opportunities.c.opportunity_type.is_(None),
                opportunities.c.source.in_(["devpost", "mlh"]),
            ).values(opportunity_type="hackathon"))
            conn.execute(schema_versions.insert().values(version=2, applied_at=utc_now()))
