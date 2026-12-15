"""SatNOGS DB transmitter export (JSON), with the satellite export for names. Data are CC BY-SA 4.0."""

from __future__ import annotations

import json
from pathlib import Path

from .base import ImportProblem, Occupancy, number, read_text

HZ_PER_MHZ = 1e6


def _load(path: str | Path) -> list[dict]:
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as exc:
        raise ImportProblem("import.error.not_json", path=str(path)) from exc
    if isinstance(data, dict) and isinstance(data.get("results"), list):
        data = data["results"]
    if not isinstance(data, list):
        raise ImportProblem("import.error.not_list", path=str(path))
    return data


def read_satnogs(path: str | Path, satellites: str | Path | None = None, **_) -> list[Occupancy]:
    """Read a transmitters export. Frequencies are taken to be in hertz (see import_formats.yaml)."""
    names: dict[str, str] = {}
    if satellites:
        for sat in _load(satellites):
            for key in ("sat_id", "norad_cat_id"):
                if sat.get(key) is not None and sat.get("name"):
                    names[str(sat[key])] = sat["name"]
    out: list[Occupancy] = []
    for tx in _load(path):
        if not isinstance(tx, dict) or not ({"downlink_low", "uplink_low"} & set(tx)):
            raise ImportProblem("import.error.not_satnogs", path=str(path))
        name = names.get(str(tx.get("sat_id"))) or names.get(str(tx.get("norad_cat_id"))) or f"NORAD {tx.get('norad_cat_id')}"
        status = tx.get("status") or ("active" if tx.get("alive") else "inactive")
        detail = ", ".join(str(x) for x in (tx.get("description"), tx.get("mode"), f"{tx['baud']:g} Bd" if tx.get("baud") else None, tx.get("service"),
                                             f"IARU: {tx['iaru_coordination']}" if tx.get("iaru_coordination") else None) if x)
        for direction, low_key, high_key in (("uplink", "uplink_low", "uplink_high"), ("downlink", "downlink_low", "downlink_high")):
            low = number(tx.get(low_key))
            if low is None:
                continue
            high = number(tx.get(high_key)) or low
            out.append(Occupancy("satnogs", name, low / HZ_PER_MHZ, high / HZ_PER_MHZ, direction, status, detail,
                                 str(tx.get("norad_cat_id")) if tx.get("norad_cat_id") is not None else None))
    return out
