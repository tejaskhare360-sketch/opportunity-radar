"""
SQLite storage layer. Deliberately minimal -- one table, one job:
persist opportunities and answer "have I seen this before?".
"""
import sqlite3
from pathlib import Path
from core.models import Opportunity

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "opportunities.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS opportunities (
    dedup_key   TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    organizer   TEXT,
    link        TEXT NOT NULL,
    source      TEXT NOT NULL,
    date_found  TEXT NOT NULL
);
"""


class Storage:
    def __init__(self, db_path: Path = DB_PATH):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.execute(SCHEMA)
        self.conn.commit()

    def is_new(self, opportunity: Opportunity) -> bool:
        cur = self.conn.execute(
            "SELECT 1 FROM opportunities WHERE dedup_key = ?",
            (opportunity.dedup_key,),
        )
        return cur.fetchone() is None

    def save(self, opportunity: Opportunity) -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO opportunities
                (dedup_key, title, organizer, link, source, date_found)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                opportunity.dedup_key,
                opportunity.title,
                opportunity.organizer,
                opportunity.link,
                opportunity.source,
                opportunity.date_found,
            ),
        )
        self.conn.commit()

    def all(self):
        cur = self.conn.execute(
            "SELECT title, organizer, link, source, date_found "
            "FROM opportunities ORDER BY date_found DESC"
        )
        return cur.fetchall()

    def close(self):
        self.conn.close()
