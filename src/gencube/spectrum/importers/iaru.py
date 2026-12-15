"""IARU coordination status, from a file the user saved: a list page, detail pages, or a typed CSV.

The pages have no export and state no terms, so GenCube reads only what the user saved and
keeps it in the private store. A list page carries names and no frequencies. Frequencies on
a detail page are found by pattern and should be checked by eye.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

from .base import ImportProblem, Occupancy, map_header, number, read_csv_rows, read_text

_TAG = re.compile(r"<[^>]+>")
_ITEM = re.compile(r"<li[^>]*>(.*?)<a[^>]+href=[\"']?([a-z_]*detail\.php\?serialnum=(\d+))", re.I | re.S)
_FREQ = re.compile(r"(\d{2,5}(?:\.\d+)?)\s*MHz", re.I)
_STATUS = {"finished": "coordinated", "formal": "in_process", "declined": "declined", "informal": "informal"}
_CSV = {"name": ["name", "sat name", "satellite"], "status": ["status"], "uplink_mhz": ["uplink_mhz", "uplink"], "downlink_mhz": ["downlink_mhz", "downlink"]}


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(_TAG.sub(" ", fragment))).strip()


def _from_csv(path) -> list[Occupancy]:
    rows = read_csv_rows(path)
    cols = map_header(rows[0], _CSV) if rows else {}
    if "name" not in cols:
        raise ImportProblem("import.error.iaru_csv", path=str(path))
    out: list[Occupancy] = []
    for row in rows[1:]:
        name = row[cols["name"]].strip()
        status = row[cols["status"]].strip() if "status" in cols and cols["status"] < len(row) else None
        found = False
        for direction, key in (("uplink", "uplink_mhz"), ("downlink", "downlink_mhz")):
            freq = number(row[cols[key]]) if key in cols and cols[key] < len(row) else None
            if freq is not None:
                out.append(Occupancy("iaru", name, freq, freq, direction, status or None))
                found = True
        if not found and name:
            out.append(Occupancy("iaru", name, None, None, None, status or None))
    return out


def read_iaru(path: str | Path, **_) -> list[Occupancy]:
    path = Path(path)
    if path.suffix.lower() == ".csv":
        return _from_csv(path)
    page = read_text(path)
    items = _ITEM.findall(page)
    if items:  # a list page: names, no frequencies
        out = []
        for body, link, serial in items:
            status = next((v for k, v in _STATUS.items() if link.lower().startswith(k)), None)
            out.append(Occupancy("iaru", _text(body), None, None, None, status, None, f"serialnum {serial}"))
        return out
    # a detail page: the first heading names the satellite; frequencies are found by pattern
    heading = re.search(r"<h\d[^>]*>(.*?)</h\d>", page, re.I | re.S) or re.search(r"<title[^>]*>(.*?)</title>", page, re.I | re.S)
    name = _text(heading.group(1)) if heading else path.stem
    text = _text(page)
    out = []
    for match in _FREQ.finditer(text):
        before = text[max(0, match.start() - 60):match.start()].lower()
        up, down = before.rfind("uplink"), before.rfind("downlink")
        direction = None if up == down else "uplink" if up > down else "downlink"
        freq = float(match.group(1))
        out.append(Occupancy("iaru", name, freq, freq, direction, None, "found by pattern on a saved detail page; check by eye"))
    if not out:
        raise ImportProblem("import.error.iaru_nothing", path=str(path))
    return out
