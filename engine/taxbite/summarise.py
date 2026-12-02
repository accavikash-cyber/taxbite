"""Turn each new story into a TaxBite card with Claude."""
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from typing import Literal

import anthropic
from pydantic import BaseModel, Field

from .sources import CATEGORIES, SOURCES

log = logging.getLogger(__name__)
MODEL = os.environ.get("TAXBITE_MODEL", "claude-haiku-5-5")
MAX_WORDS = 65
HINTS = {s["name"]: s["hint"] for s in SOURCES}

SYSTEM = """You write news cards for TaxBite, an app for Indian chartered accountants,
advocates, tax practitioners and corporate finance teams.

For each story:
- Decide if it is relevant: Indian direct tax, GST/customs/indirect tax, company law/MCA,
  audit/ICAI/NFRA, tax or corporate judgments, SEBI/RBI compliance, or due dates.
  General business, markets or politics news is not relevant. Forum threads, reader
  queries, course or webinar promotions and job posts are not relevant.
- Write a headline of at most 12 words.
- Write a summary of 45 to 60 words (hard limit: 60), in your own words, in plain English.
  Lead with what changed and who it affects. Every sentence must carry a fact; never
  comment on the source itself (no "the source text is brief", "details are not
  available", "this is commentary"). Keep section numbers, notification/circular numbers,
  case names, amounts and dates exactly as given. Never invent a fact that is not in
  the source text; if a detail is missing, leave it out.
- Pick one category."""


class Card(BaseModel):
    is_relevant: bool
    headline: str = Field(description="At most 12 words")
    summary: str = Field(description="45 to 60 words")
    category: Literal[tuple(CATEGORIES)]  # type: ignore[valid-type]


def _card(client, r):
    hint = HINTS.get(r["source"])
    prompt = (
        f"Source: {r['source']}" + (f" (usually {hint})" if hint else "")
        + f"\nTitle: {r['title']}\nText: {r['raw_text'] or '(title only)'}\nLink: {r['link']}"
    )
    messages = [{"role": "user", "content": prompt}]
    card = None
    for _ in range(2):  # one retry if the summary runs long
        resp = client.messages.parse(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM,
            messages=messages,
            output_format=Card,
            output_config={"effort": "low"},
        )
        if resp.stop_reason == "refusal" or resp.parsed_output is None:
            return card
        card = resp.parsed_output
        n = len(card.summary.split())
        if n <= MAX_WORDS:
            return card
        messages = messages + [
            {"role": "assistant", "content": resp.content},
            {"role": "user", "content": f"That summary is {n} words. Rewrite the card with a summary of 45 to 60 words."},
        ]
    return card


def summarise_pending(db, client: anthropic.Anthropic | None = None, limit: int = 50,
                      workers: int = 8) -> int:
    """Summarise up to `limit` new stories, several at a time. Newest first."""
    client = client or anthropic.Anthropic()
    rows = db.execute(
        "SELECT * FROM stories WHERE status='new'"
        " ORDER BY COALESCE(published_at, fetched_at) DESC LIMIT ?", (limit,)
    ).fetchall()
    if len(rows) < limit:  # spare capacity: tidy up older cards that ran long
        recent = db.execute(
            "SELECT * FROM stories WHERE status='summarised'"
            " ORDER BY COALESCE(published_at, fetched_at) DESC LIMIT 500"
        ).fetchall()
        rows += [r for r in recent if len((r["summary"] or "").split()) > MAX_WORDS][: limit - len(rows)]
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_card, client, r): r for r in rows}
        for fut in as_completed(futures):
            r = futures[fut]
            try:
                c = fut.result()
            except anthropic.RateLimitError:
                log.warning("rate limited on %s; will retry next cycle", r["id"])
                continue
            except Exception as exc:  # bad JSON, API error etc.: skip this story, keep going
                log.error("story %s failed: %s", r["id"], str(exc)[:200])
                db.execute("UPDATE stories SET status='error' WHERE id=?", (r["id"],))
                continue
            if c is None:
                db.execute("UPDATE stories SET status='error' WHERE id=?", (r["id"],))
                continue
            db.execute(
                "UPDATE stories SET headline=?, summary=?, category=?, is_relevant=?, status=?"
                " WHERE id=?",
                (c.headline, c.summary, c.category, int(c.is_relevant),
                 "summarised" if c.is_relevant else "skipped", r["id"]),
            )
            done += 1
    db.commit()
    return done
