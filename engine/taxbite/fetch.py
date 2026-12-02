"""Poll every source and store stories we haven't seen."""
import html
import logging
import re
from datetime import datetime, timezone

import feedparser
import requests

from .sources import SOURCES
from .store import add_if_new

log = logging.getLogger(__name__)
HEADERS = {"User-Agent": "TaxBiteBot/0.1 (news summariser)"}


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def published(entry) -> str | None:
    t = entry.get("published_parsed") or entry.get("updated_parsed")
    return datetime(*t[:6], tzinfo=timezone.utc).isoformat() if t else None


def poll(db) -> dict:
    stats = {}
    for src in SOURCES:
        try:
            resp = requests.get(src["url"], headers=HEADERS, timeout=20)
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)
        except Exception as exc:  # one bad source must not stop the rest
            log.warning("source %s failed: %s", src["name"], exc)
            stats[src["name"]] = "error"
            continue
        new = 0
        for e in feed.entries[:50]:
            link, title = e.get("link"), clean(e.get("title"))
            if not link or not title:
                continue
            body = clean(e.get("summary") or e.get("description") or "")
            if add_if_new(db, source=src["name"], link=link, title=title,
                          raw_text=body[:4000], published_at=published(e)):
                new += 1
        db.commit()
        stats[src["name"]] = new
    return stats
