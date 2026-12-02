import types, json
from unittest import mock
from taxbite import store, fetch, summarise
RSS = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
<item><title>CBDT extends due date for ITR filing for AY 2026-27 - Taxscan</title><link>https://ex.com/a?utm=1</link><description>&lt;p&gt;The CBDT vide Circular No. 12/2026 extended the due date u/s 139(1) to 15 Dec 2026.&lt;/p&gt;</description><pubDate>Wed, 02 Dec 2026 10:00:00 GMT</pubDate></item>
<item><title>CBDT extends due date for ITR filing for AY 2026-27 - TaxGuru</title><link>https://other.com/b</link><description>dup</description></item>
</channel></rss>"""
db = store.connect(":memory:")
with mock.patch("requests.get", return_value=types.SimpleNamespace(content=RSS, raise_for_status=lambda: None)):
    print(fetch.poll(db))
assert db.execute("select count(*) from stories").fetchone()[0] == 1, "dedupe failed"
card = summarise.Card(is_relevant=True, headline="ITR due date extended to 15 December", summary="x "*50, category="Direct Tax")
fake = mock.MagicMock()
fake.messages.parse.return_value = types.SimpleNamespace(stop_reason="end_turn", parsed_output=card)
print("summarised", summarise.summarise_pending(db, client=fake))
kw = fake.messages.parse.call_args.kwargs; print(kw["model"], kw["output_config"])
import run, pathlib; print("exported", run.export(db, pathlib.Path("feed.json"))); print(json.load(open("feed.json"))[0]["category"])
try: summarise.Card(is_relevant=True, headline="h", summary="s", category="Crypto"); print("BAD")
except Exception: print("category validation ok")
