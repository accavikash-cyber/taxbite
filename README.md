# TaxBite

50-word news for India's tax and compliance world: direct tax, GST, MCA, audit/ICAI,
judgments, SEBI/RBI and due dates.

- `engine/`: the news engine. See [engine/README.md](engine/README.md).
- `.github/workflows/news-engine.yml` runs it every 5 minutes on GitHub.
- `data/feed.json` is the latest feed, which the apps read.

Setup: add a repository secret named `ANTHROPIC_API_KEY` (Settings, then Secrets and
variables, then Actions). Without it the engine still collects stories but doesn't summarise them.
