"""The allocations table of ``data/spectrum/allocations.yaml``."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from gencube.core import find_repo_root, read_yaml

SCHEMA = "gencube.allocations/1"


@dataclass(frozen=True)
class Allocation:
    id: str
    band: str
    low_mhz: float
    high_mhz: float
    service: str
    direction: str  # earth_to_space, space_to_earth, both
    status: str  # primary, secondary, footnote
    footnotes: tuple[str, ...]
    routes: tuple[str, ...]
    uses: tuple[str, ...]
    confidence: str
    source: str
    note: dict = field(default_factory=dict, hash=False, compare=False)
    pending: str | None = None
    conventional_sub_band_mhz: tuple[float, float] | None = None

    def contains(self, frequency_mhz: float) -> bool:
        return self.low_mhz <= frequency_mhz <= self.high_mhz

    def overlaps(self, low_mhz: float, high_mhz: float) -> bool:
        return self.low_mhz <= high_mhz and low_mhz <= self.high_mhz

    @property
    def width_khz(self) -> float:
        return (self.high_mhz - self.low_mhz) * 1000.0

    def serves(self, direction: str) -> bool:
        """direction is uplink, downlink or both."""
        if self.direction == "both" or direction == "both":
            return True
        return {"uplink": "earth_to_space", "downlink": "space_to_earth"}[direction] == self.direction


@dataclass(frozen=True)
class AllocationTable:
    rows: tuple[Allocation, ...]
    raw: dict = field(hash=False, compare=False)

    def at(self, frequency_mhz: float) -> list[Allocation]:
        return [r for r in self.rows if r.contains(frequency_mhz)]

    def by_id(self, row_id: str) -> Allocation:
        for r in self.rows:
            if r.id == row_id:
                return r
        raise KeyError(row_id)

    def service_name(self, service: str, lang: str = "en") -> str:
        return self.raw["services"].get(service, {}).get(lang, service.replace("_", " "))


@lru_cache(maxsize=None)
def _load(root: str) -> AllocationTable:
    path = Path(root) / "data" / "spectrum" / "allocations.yaml"
    raw = read_yaml(path)
    if raw.get("schema") != SCHEMA:
        raise ValueError(f"{path}: expected schema {SCHEMA}")
    rows = []
    for r in raw["rows"]:
        sub = r.get("conventional_sub_band_mhz")
        rows.append(Allocation(
            id=r["id"], band=r["band"], low_mhz=float(r["low_mhz"]), high_mhz=float(r["high_mhz"]), service=r["service"],
            direction=r["direction"], status=r["status"], footnotes=tuple(r.get("footnotes", [])), routes=tuple(r.get("routes", [])),
            uses=tuple(r.get("uses", [])), confidence=r["confidence"], source=r["source"], note=r.get("note", {}),
            pending=r.get("pending"), conventional_sub_band_mhz=tuple(sub) if sub else None,
        ))
    return AllocationTable(rows=tuple(rows), raw=raw)


def load_allocations(root: str | Path | None = None) -> AllocationTable:
    return _load(str(Path(root) if root else find_repo_root()))
