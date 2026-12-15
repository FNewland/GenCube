"""Shared pieces of the importers: the occupancy record, header matching, number reading."""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from gencube.core import find_repo_root, read_yaml


class ImportProblem(ValueError):
    """The file cannot be read as the format named. ``key`` is an i18n key."""

    def __init__(self, key: str, **params):
        super().__init__(key)
        self.key, self.params = key, params


@dataclass
class Occupancy:
    """One known use of spectrum, as read from an imported file."""

    source: str  # satnogs, ised, itu, iaru
    name: str
    low_mhz: float | None
    high_mhz: float | None
    direction: str | None = None  # uplink, downlink
    status: str | None = None
    detail: str | None = None
    reference: str | None = None
    country: str | None = None

    def as_dict(self) -> dict:
        return {k: v for k, v in asdict(self).items() if v is not None}

    @classmethod
    def from_dict(cls, raw: dict) -> "Occupancy":
        return cls(**{k: raw.get(k) for k in cls.__dataclass_fields__})

    def overlaps(self, low_mhz: float, high_mhz: float) -> bool:
        if self.low_mhz is None:
            return False
        return self.low_mhz <= high_mhz and low_mhz <= (self.high_mhz if self.high_mhz is not None else self.low_mhz)

    @property
    def centre_mhz(self) -> float | None:
        if self.low_mhz is None:
            return None
        return (self.low_mhz + (self.high_mhz if self.high_mhz is not None else self.low_mhz)) / 2.0


@lru_cache(maxsize=None)
def _formats(root: str) -> dict:
    return read_yaml(Path(root) / "data" / "spectrum" / "import_formats.yaml")


def load_formats(root: str | Path | None = None) -> dict:
    return _formats(str(Path(root) if root else find_repo_root()))


def number(text) -> float | None:
    if text is None:
        return None
    text = str(text).strip().replace(",", "")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def read_text(path: str | Path) -> str:
    data = Path(path).read_bytes()
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1")


def read_csv_rows(path: str | Path) -> list[list[str]]:
    text = read_text(path)
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    return [row for row in csv.reader(text.splitlines(), dialect) if any(cell.strip() for cell in row)]


def map_header(header: list[str], aliases: dict[str, list[str]], overrides: dict[str, str] | None = None) -> dict[str, int]:
    """Column index of each wanted name, matched on the header without regard to case."""
    index = {h.strip().lower(): n for n, h in enumerate(header)}
    out: dict[str, int] = {}
    for name, names in aliases.items():
        for candidate in [(overrides or {}).get(name), *names]:
            if candidate and candidate.strip().lower() in index:
                out[name] = index[candidate.strip().lower()]
                break
    return out


def cell(row: list[str], columns: dict[str, int], name: str) -> str | None:
    n = columns.get(name)
    if n is None or n >= len(row):
        return None
    return row[n].strip() or None


def band_from(row: list[str], columns: dict[str, int]) -> tuple[float | None, float | None]:
    """Lower and upper limit in MHz from low/high columns, or from a centre frequency and a bandwidth."""
    low, high = number(cell(row, columns, "low_mhz")), number(cell(row, columns, "high_mhz"))
    if low is None:
        centre = number(cell(row, columns, "frequency_mhz"))
        width = number(cell(row, columns, "occupied_bandwidth_khz"))
        if centre is None:
            return None, None
        half = (width or 0.0) / 2000.0
        return round(centre - half, 6), round(centre + half, 6)
    return low, high if high is not None else low
