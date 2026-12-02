"""News sources TaxBite watches.

Each source is an RSS/Atom feed. Google News search feeds let us cover
government sites (CBDT, CBIC, MCA, ICAI, courts) that don't publish RSS
themselves. Add or remove rows here; nothing else needs to change.
"""
from urllib.parse import quote_plus


def gnews(query: str) -> str:
    return (
        "https://news.google.com/rss/search?q="
        + quote_plus(query + " when:1d")
        + "&hl=en-IN&gl=IN&ceid=IN:en"
    )


SOURCES = [
    # --- Specialist tax/compliance publishers ---
    {"name": "TaxGuru", "url": "https://taxguru.in/feed/", "hint": None},
    {"name": "Taxscan", "url": "https://www.taxscan.in/feed", "hint": None},
    {"name": "CAclubindia", "url": "https://www.caclubindia.com/rss/news.xml", "hint": None},
    {"name": "ET Wealth Tax", "url": "https://economictimes.indiatimes.com/wealth/tax/rssfeeds/47119912.cms", "hint": None},
    # --- Regulators with their own RSS ---
    {"name": "SEBI", "url": "https://www.sebi.gov.in/sebirss.xml", "hint": "SEBI/RBI"},
    {"name": "RBI Notifications", "url": "https://www.rbi.org.in/notifications_rss.xml", "hint": "SEBI/RBI"},
    {"name": "RBI Press", "url": "https://www.rbi.org.in/pressreleases_rss.xml", "hint": "SEBI/RBI"},
    # --- Official bodies and courts via Google News search ---
    {"name": "CBDT / Income Tax", "url": gnews('CBDT OR "income tax department" notification OR circular'), "hint": "Direct Tax"},
    {"name": "CBIC / GST", "url": gnews('CBIC OR GSTN OR "GST Council" notification OR circular OR advisory'), "hint": "GST/Indirect"},
    {"name": "Customs", "url": gnews('CBIC customs notification OR "customs duty"'), "hint": "GST/Indirect"},
    {"name": "MCA", "url": gnews('"Ministry of Corporate Affairs" OR MCA21 OR ROC compliance'), "hint": "MCA/Company Law"},
    {"name": "ICAI", "url": gnews('ICAI OR "chartered accountants" audit OR NFRA'), "hint": "Audit/ICAI"},
    {"name": "Judgments", "url": gnews('ITAT OR CESTAT OR NCLT OR NCLAT OR "High Court" OR "Supreme Court" tax OR GST ruling'), "hint": "Judgments"},
    {"name": "Due dates", "url": gnews('"due date" extended GST OR ITR OR TDS OR ROC'), "hint": "Due Dates"},
]

CATEGORIES = [
    "Direct Tax",
    "GST/Indirect",
    "MCA/Company Law",
    "Audit/ICAI",
    "Judgments",
    "SEBI/RBI",
    "Due Dates",
    "Other",
]
