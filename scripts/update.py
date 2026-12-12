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

URL = "https://tnagriculture.in/ARS/home/reservoir"
OUT = Path(__file__).resolve().parent.parent / "data.json"
LEVEL_COL = 3  # "Current Year Level (Feet)" is the 4th column of the table



class RowParser(HTMLParser):
    """Collects table rows, handling missing closing tr tags."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self._row = None
        self._cell = None

    def _finish_cell(self):
        if self._row is not None and self._cell is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None

    def _finish_row(self):
        if self._row is not None:
            self._finish_cell()
            if self._row:
                self.rows.append(self._row)
            self._row = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._finish_row()
            self._row = []

        elif tag in ("td", "th") and self._row is not None:
            self._finish_cell()
            self._cell = []

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self._finish_cell()

        elif tag == "tr":
            self._finish_row()

    def close(self):
        super().close()
        self._finish_row()

def fetch(url):
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (dam-level-bot)"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 * (attempt + 1))
    raise SystemExit(f"Could not fetch {url}: {last}")


def num(cell):
    """Turn a table cell into a float, or None when it is blank or not a number."""
    try:
        return float(cell.replace(",", "").strip())
    except (ValueError, AttributeError):
        return None


def parse(html):
    parser = RowParser()
    parser.feed(html)
    parser.close()

    row = None
    for r in parser.rows:
        if r and r[0].strip().lower().startswith("periyar") and len(r) > LEVEL_COL:
            if num(r[LEVEL_COL]) is not None:
                row = r
                break
    if row is None:
        raise SystemExit("Periyar row not found - has the page layout changed?")

    def col(i):
        return num(row[i]) if i < len(row) else None

    level = col(LEVEL_COL)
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

    return {
        "level_ft": level,
        "date": date,
        "full_depth_ft": col(1),
        "capacity_mcft": col(2),
        "storage_mcft": col(4),
        "inflow_cusecs": col(5),
        "outflow_cusecs": col(6),
        "last_year_level_ft": col(7),
    }


def main():
    if len(sys.argv) > 1:
        html = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    else:
        html = fetch(URL)

    data = parse(html)
    data["updated_at"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["source"] = URL
    OUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Periyar level {data['level_ft']} ft on {data['date']} -> {OUT}")


if __name__ == "__main__":
    main()
