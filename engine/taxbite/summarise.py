"""Turn each new story into a TaxBite card with Claude."""
import logging
import os
from typing import Literal

import anthropic
from pydantic import BaseModel, Field

from .sources import CATEGORIES, SOURCES

log = logging.getLogger(__name__)
MODEL = os.environ.get("TAXBITE_MODEL", "claude-haiku-5-5")
HINTS = {s["name"]: s["hint"] for s in SOURCES}

SYSTEM = """You write news cards for TaxBite, an app for Indian chartered accountants,
advocates, tax practitioners and corporate finance teams.

For each story:
- Decide if it is relevant: Indian direct tax, GST/customs/indirect tax, company law/MCA,
  audit/ICAI/NFRA, tax or corporate judgments, SEBI/RBI compliance, or due dates.
  General business, markets or politics news is not relevant.
- Write a headline of at most 12 words.
- Write a summary of 45 to 60 words, in your own words, in plain English. Lead with what
  changed and who it affects. Keep section numbers, notification/circular numbers,
  case names, amounts and dates exactly as given. Never invent a fact that is not in
  the source text; if a detail is missing, leave it out.
- Pick one category."""


class Card(BaseModel):
    is_relevant: bool
    headline: str = Field(description="At most 12 words")
    summary: str = Field(description="45 to 60 words")
    category: Literal[tuple(CATEGORIES)]  # type: ignore[valid-type]


def summarise_pending(db, client: anthropic.Anthropic | None = None, limit: int = 50) -> int:
    client = client or anthropic.Anthropic()
    rows = db.execute(
        "SELECT * FROM stories WHERE status='new' ORDER BY fetched_at LIMIT ?", (limit,)
    ).fetchall()
    done = 0
    for r in rows:
        hint = HINTS.get(r["source"])
        prompt = (
            f"Source: {r['source']}" + (f" (usually {hint})" if hint else "")
            + f"\nTitle: {r['title']}\nText: {r['raw_text'] or '(title only)'}\nLink: {r['link']}"
        )
        try:
            resp = client.messages.parse(
                model=MODEL,
                max_tokens=2000,
                system=SYSTEM,
                messages=[{"role": "user", "content": prompt}],
                output_format=Card,
                output_config={"effort": "low"},
            )
            if resp.stop_reason == "refusal" or resp.parsed_output is None:
                db.execute("UPDATE stories SET status='error' WHERE id=?", (r["id"],))
                continue
            c = resp.parsed_output
            db.execute(
                "UPDATE stories SET headline=?, summary=?, category=?, is_relevant=?, status=?"
                " WHERE id=?",
                (c.headline, c.summary, c.category, int(c.is_relevant),
                 "summarised" if c.is_relevant else "skipped", r["id"]),
            )
            done += 1
        except anthropic.RateLimitError:
            log.warning("rate limited; will retry next cycle")
            break
        except anthropic.APIStatusError as exc:
            log.error("story %s failed: %s", r["id"], exc)
            db.execute("UPDATE stories SET status='error' WHERE id=?", (r["id"],))
        db.commit()
    return done
