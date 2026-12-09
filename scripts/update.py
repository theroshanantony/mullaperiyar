#!/usr/bin/env python3
"""Read the Periyar row from the TN Agriculture reservoir page and write data.json.

Usage:
    python3 scripts/update.py              # fetch the live page
    python3 scripts/update.py page.html    # parse a saved copy (for testing)
"""
import datetime
import json
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE_URL = "https://tnagriculture.in/ARS/home/reservoir"
OUT = Path(__file__).resolve().parent.parent / "data.json"
DEFAULT_LEVEL_COL = 3  # "Current Year Level (Feet)" is the 4th column of the table


class RowParser(HTMLParser):
    """Collects every <tr> as a list of cell texts."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self._row = None
        self._cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._row is not None and self._cell is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None


def fetch(url):
    last = None
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 * (attempt + 1))
    raise SystemExit(f"Could not fetch {url}: {last}")


def find_level_col(rows):
    """Find the 'Current Year Level (Feet)' column index if a header row is present."""
    for row in rows:
        for idx, cell in enumerate(row):
            normalized = " ".join(cell.lower().split())
            if "current year level" in normalized and "feet" in normalized:
                return idx
    return DEFAULT_LEVEL_COL


def parse(html):
    parser = RowParser()
    parser.feed(html)

    level_col = find_level_col(parser.rows)
    level = None

    for row in parser.rows:
        if not row:
            continue
        name = row[0].strip().lower().rstrip("*").strip()
        if name.startswith("periyar"):
            if len(row) <= level_col:
                continue
            try:
                level = float(row[level_col])
            except ValueError:
                continue
            break

    if level is None:
        sample_labels = [r[0] for r in parser.rows if r][:20]
        print(f"Debug: fetched {len(html)} chars, {len(parser.rows)} rows, level_col={level_col}")
        print(f"Debug: first cell of up to 20 rows: {sample_labels}")
        raise SystemExit("Periyar row not found - has the page layout changed?")

    if not (0 < level <= 160):
        raise SystemExit(f"Periyar level {level} looks wrong; not writing data.json")

    # page date looks like "DATE :- 09-12-2026"
    text = re.sub(r"<[^>]+>", " ", html)
    m = re.search(r"DATE\s*:-\s*(\d{2})-(\d{2})-(\d{4})", text)
    if m:
        date = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    else:
        ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
        date = datetime.datetime.now(ist).date().isoformat()

    return level, date


def main():
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    today_ist = datetime.datetime.now(ist).date().isoformat()
    url = f"{BASE_URL}/{today_ist}"

    if len(sys.argv) > 1:
        html = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
        source = sys.argv[1]
    else:
        html = fetch(url)
        source = url

    level, date = parse(html)
    data = {
        "level_ft": level,
        "date": date,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": source,
    }
    OUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Periyar level {level} ft on {date} -> {OUT}")


if __name__ == "__main__":
    main()
