"""ISED Spectrum Management System extracts: the TAFL radio authorization layout, or any extract with a header row."""

from __future__ import annotations

from pathlib import Path

from .base import ImportProblem, Occupancy, band_from, cell, load_formats, map_header, number, read_csv_rows


def read_ised(path: str | Path, layout: str | None = None, columns: dict[str, str] | None = None, root=None, **_) -> list[Occupancy]:
    """``layout`` is ``tafl`` (columns by position) or ``header``; when absent it is chosen from the first row."""
    formats = load_formats(root)["sources"]["ised"]["formats"]
    rows = read_csv_rows(path)
    if not rows:
        raise ImportProblem("import.error.empty", path=str(path))
    if layout is None:
        layout = "tafl" if len(rows[0]) >= 50 else "header"
    out: list[Occupancy] = []
    if layout == "tafl":
        pos = formats["tafl"]["columns"]
        for row in rows:
            freq = number(cell(row, pos, "frequency_mhz"))
            if freq is None:  # header row, or a row without a frequency
                continue
            width = number(cell(row, pos, "occupied_bandwidth_khz")) or 0.0
            name = cell(row, pos, "satellite_name") or cell(row, pos, "station_location") or "?"
            station = cell(row, pos, "station_location")
            detail = ", ".join(x for x in (cell(row, pos, "emission_designator"), station if station != name else None, cell(row, pos, "call_sign"),
                                           cell(row, pos, "itu_class"), cell(row, pos, "provinces")) if x)
            out.append(Occupancy("ised", name, round(freq - width / 2000.0, 6), round(freq + width / 2000.0, 6), None,
                                 cell(row, pos, "authorization_status"), detail or None, cell(row, pos, "authorization_number"), "CAN"))
        if not out:
            raise ImportProblem("import.error.no_rows", path=str(path))
        return out
    cols = map_header(rows[0], formats["header"]["aliases"], columns)
    if not ({"low_mhz", "frequency_mhz"} & set(cols)):
        raise ImportProblem("import.error.no_frequency_column", path=str(path), header=", ".join(rows[0]))
    for row in rows[1:]:
        low, high = band_from(row, cols)
        if low is None:
            continue
        detail = ", ".join(x for x in (cell(row, cols, "emission_designator"), cell(row, cols, "service")) if x)
        out.append(Occupancy("ised", cell(row, cols, "name") or "?", low, high, None, cell(row, cols, "status"), detail or None, cell(row, cols, "reference"), "CAN"))
    return out
