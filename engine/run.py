"""TaxBite news engine.

  python run.py --once        # one cycle: fetch, summarise, export
  python run.py --every 180   # loop every 3 minutes
  python run.py --fetch-only  # no AI calls (useful for testing sources)
"""
import argparse
import os
import json
import logging
import time
from pathlib import Path

from taxbite import fetch, store, summarise

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("taxbite")


def export(db, path: Path, limit: int = 300):
    rows = db.execute(
        "SELECT id, headline, summary, category, source, link, published_at, fetched_at"
        " FROM stories WHERE status='summarised'"
        " ORDER BY COALESCE(published_at, fetched_at) DESC LIMIT ?", (limit,)
    ).fetchall()
    path.write_text(json.dumps([dict(r) for r in rows], indent=2, ensure_ascii=False))
    return len(rows)


def cycle(db, args):
    stats = fetch.poll(db)
    log.info("fetched: %s", stats)
    if not args.fetch_only:
        log.info("summarised %d stories", summarise.summarise_pending(db, limit=args.limit))
    log.info("feed has %d cards", export(db, Path(args.out)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--db", default="taxbite.db")
    p.add_argument("--out", default="feed.json")
    p.add_argument("--once", action="store_true")
    p.add_argument("--every", type=int, default=180, help="seconds between cycles")
    p.add_argument("--fetch-only", action="store_true")
    p.add_argument("--limit", type=int, default=200, help="max stories to summarise per cycle")
    args = p.parse_args()
    if not args.fetch_only and not (os.environ.get("ANTHROPIC_API_KEY") or "").strip():
        log.warning("ANTHROPIC_API_KEY not set: fetching only, no summaries")
        args.fetch_only = True
    for f in (args.db, args.out):
        Path(f).parent.mkdir(parents=True, exist_ok=True)
    db = store.connect(args.db)
    while True:
        cycle(db, args)
        if args.once:
            break
        time.sleep(args.every)


if __name__ == "__main__":
    main()
