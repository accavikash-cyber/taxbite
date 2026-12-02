# TaxBite news engine (step 1)

Watches tax and compliance sources, removes duplicates, and turns each relevant
story into a card: a headline of up to 12 words, a 45 to 60 word summary, a
category and a link to the original.

## Flow
1. `fetch.py` polls every feed in `sources.py` (publishers, SEBI/RBI RSS, and Google
   News searches covering CBDT, CBIC/GST, customs, MCA, ICAI, courts and due dates).
2. `store.py` saves new items in SQLite and skips repeats, by link and by similar title.
3. `summarise.py` sends each new item to Claude, which returns a structured card. Off-topic
   items are marked `skipped`.
4. `run.py` writes `feed.json`, which the web and Android apps will read.

## Run
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=...       # from console.anthropic.com
    python run.py --fetch-only --once  # test the sources, no AI cost
    python run.py --every 180          # live: every 3 minutes

Model: `TAXBITE_MODEL` (default `claude-haiku-5-5`, the lowest-cost option, about $5 a month; set `claude-opus-5-5` for the strongest).

## Status
- Offline tests pass (`python test_offline.py`): fetch, duplicate check, summary
  validation and export.
- Not yet run against the live sources: the cloud sandbox blocked those sites, and
  no API key is set yet.
