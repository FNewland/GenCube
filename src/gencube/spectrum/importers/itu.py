"""ITU Space Explorer export, or BR IFIC tables exported to CSV, with a header row.

ITU data are not redistributed: the records stay in the private store and are marked so.
"""

from __future__ import annotations

from pathlib import Path

from .base import ImportProblem, Occupancy, band_from, cell, load_formats, map_header, read_csv_rows

_DIRECTION = {"e": "downlink", "r": "uplink", "emission": "downlink", "reception": "uplink", "downlink": "downlink", "uplink": "uplink"}


def read_itu(path: str | Path, columns: dict[str, str] | None = None, root=None, **_) -> list[Occupancy]:
    """The direction column is read from the space station's side: E (emission) is a downlink, R (reception) an uplink."""
    aliases = load_formats(root)["sources"]["itu"]["formats"]["header"]["aliases"]
    rows = read_csv_rows(path)
    if not rows:
        raise ImportProblem("import.error.empty", path=str(path))
    cols = map_header(rows[0], aliases, columns)
    if not ({"low_mhz", "frequency_mhz"} & set(cols)):
        raise ImportProblem("import.error.no_frequency_column", path=str(path), header=", ".join(rows[0]))
    out: list[Occupancy] = []
    for row in rows[1:]:
        low, high = band_from(row, cols)
        if low is None:
            continue
        direction = _DIRECTION.get((cell(row, cols, "direction") or "").lower())
        out.append(Occupancy("itu", cell(row, cols, "name") or "?", low, high, direction, cell(row, cols, "status"),
                             cell(row, cols, "emission_designator"), cell(row, cols, "reference"), cell(row, cols, "administration")))
    return out
