"""SQLite storage with duplicate detection."""
import hashlib
import re
import sqlite3
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS stories (
    id            TEXT PRIMARY KEY,      -- hash of the canonical link
    title_key     TEXT NOT NULL,         -- normalised title, catches the same story from two sources
    source        TEXT NOT NULL,
    link          TEXT NOT NULL,
    title         TEXT NOT NULL,
    raw_text      TEXT,
    published_at  TEXT,
    fetched_at    TEXT NOT NULL,
    headline      TEXT,
    summary       TEXT,
    category      TEXT,
    is_relevant   INTEGER,
    status        TEXT NOT NULL DEFAULT 'new'   -- new | summarised | skipped | error
);
CREATE INDEX IF NOT EXISTS idx_title_key ON stories(title_key);
CREATE INDEX IF NOT EXISTS idx_status ON stories(status);
"""


def connect(path: str) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def link_id(link: str) -> str:
    link = re.sub(r"[?#].*$", "", link.strip().lower()).rstrip("/")
    return hashlib.sha256(link.encode()).hexdigest()[:20]


def title_key(title: str) -> str:
    # Google News appends " - Publisher"; drop it, then keep only words.
    title = re.sub(r"\s+-\s+[^-]+$", "", title)
    words = re.findall(r"[a-z0-9]+", title.lower())
    return " ".join(words[:12])


def add_if_new(db, *, source, link, title, raw_text, published_at) -> bool:
    sid, tkey = link_id(link), title_key(title)
    if db.execute("SELECT 1 FROM stories WHERE id=? OR title_key=?", (sid, tkey)).fetchone():
        return False
    db.execute(
        "INSERT INTO stories (id,title_key,source,link,title,raw_text,published_at,fetched_at)"
        " VALUES (?,?,?,?,?,?,?,?)",
        (sid, tkey, source, link, title, raw_text, published_at,
         datetime.now(timezone.utc).isoformat()),
    )
    return True
