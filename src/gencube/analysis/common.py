"""Shared pieces of the envelope analyses: constants, the grid store, results.

An *envelope* is a table computed once over a grid of design parameters. A mission
that falls inside the grid gets its margins by lookup; a mission outside the grid is
told which analysis it needs. The tables are analysis: they do not qualify anything.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from gencube.core import find_repo_root

ENVELOPE_SCHEMA = "gencube.envelope/1"
INPUT_SCHEMA = "gencube.envelope_input/1"

# Physical constants (CODATA and WGS-84 / EGM-96 values).
RE_KM = 6378.137
MU_KM3_S2 = 398600.4418
J2 = 1.08262668e-3
SIGMA = 5.670374419e-8
K_BOLTZMANN = 1.380649e-23
AMU = 1.66053907e-27
G0 = 9.80665
YEAR_S = 365.25 * 86400.0
TROPICAL_YEAR_D = 365.2422
OBLIQUITY_DEG = 23.4393
ISS_INCLINATION_DEG = 51.64

try:  # the C loader is several times faster on the larger tables
    _Loader = yaml.CSafeLoader
    _Dumper = yaml.CSafeDumper
except AttributeError:  # pragma: no cover
    _Loader = yaml.SafeLoader
    _Dumper = yaml.SafeDumper


def read_yaml(path: str | Path) -> Any:
    with open(path, encoding="utf-8") as fh:
        return yaml.load(fh, Loader=_Loader)


def data_root(root: str | Path | None = None) -> Path:
    return Path(root) if root else find_repo_root()


def envelope_dir(root: str | Path | None = None) -> Path:
    return data_root(root) / "data" / "envelope"


@lru_cache(maxsize=None)
def _inputs_cached(path: str) -> dict:
    doc = read_yaml(path)
    if doc.get("schema") != INPUT_SCHEMA:
        raise ValueError(f"{path}: expected schema {INPUT_SCHEMA}")
    return doc


def inputs(name: str, root: str | Path | None = None) -> dict:
    """Read one input file of data/envelope/inputs (sizes, power, thermal, ...)."""
    return _inputs_cached(str(envelope_dir(root) / "inputs" / f"{name}.yaml"))


def val(node: Any) -> Any:
    """The bare value of an input entry written either bare or as {value: ..., confidence: ...}."""
    if isinstance(node, dict) and "value" in node:
        return node["value"]
    return node


def conf(node: Any, default: str = "assumed") -> str:
    if isinstance(node, dict) and "confidence" in node:
        return str(node["confidence"])
    return default


@dataclass
class Assumption:
    """One stated assumption of an analysis, with its confidence."""

    id: str
    value: Any = None
    unit: str | None = None
    confidence: str = "assumed"
    source: str | None = None

    def as_dict(self, texts: dict[str, str]) -> dict:
        out: dict[str, Any] = {"id": self.id, "text": texts}
        if self.value is not None:
            out["value"] = self.value
        if self.unit:
            out["unit"] = self.unit
        out["confidence"] = self.confidence
        if self.source:
            out["source"] = self.source
        return out


@dataclass
class Axis:
    name: str
    values: list
    unit: str | None = None

    @property
    def numeric(self) -> bool:
        return all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in self.values)


class OutsideGrid(Exception):
    """A lookup fell outside the grid. ``axis`` names the axis and ``value`` the offending value."""

    def __init__(self, axis: str, value: Any, allowed: list):
        super().__init__(f"{axis}={value!r} is outside the grid")
        self.axis = axis
        self.value = value
        self.allowed = allowed

    def as_dict(self) -> dict:
        numeric = all(isinstance(v, (int, float)) for v in self.allowed)
        return {
            "axis": self.axis,
            "value": self.value,
            "grid": [min(self.allowed), max(self.allowed)] if numeric and self.allowed else list(self.allowed),
        }


class Envelope:
    """One envelope file: axes, tables over those axes, assumptions."""

    def __init__(self, doc: dict):
        if doc.get("schema") != ENVELOPE_SCHEMA:
            raise ValueError(f"expected schema {ENVELOPE_SCHEMA}, found {doc.get('schema')!r}")
        self.doc = doc
        self.id = doc["id"]
        self.axes = {a["name"]: Axis(a["name"], list(a["values"]), a.get("unit")) for a in doc["axes"]}
        self.tables = doc["tables"]
        self._arrays: dict[str, np.ndarray] = {}

    @classmethod
    def load(cls, envelope_id: str, root: str | Path | None = None) -> "Envelope":
        return _load_envelope(str(envelope_dir(root) / f"{envelope_id}.yaml"))

    def array(self, table: str) -> np.ndarray:
        if table not in self._arrays:
            self._arrays[table] = np.array(self.tables[table]["values"], dtype=float)
        return self._arrays[table]

    def table_axes(self, table: str) -> list[Axis]:
        return [self.axes[name] for name in self.tables[table]["axes"]]

    def check(self, table: str, **coords) -> list[OutsideGrid]:
        """Return the axes on which ``coords`` fall outside the grid of ``table`` (empty when inside)."""
        problems = []
        for axis in self.table_axes(table):
            if axis.name not in coords:
                raise KeyError(f"lookup in {self.id}.{table} needs {axis.name}")
            v = coords[axis.name]
            if axis.numeric:
                if v is None or not (min(axis.values) - 1e-9 <= float(v) <= max(axis.values) + 1e-9):
                    problems.append(OutsideGrid(axis.name, v, axis.values))
            elif v not in axis.values:
                problems.append(OutsideGrid(axis.name, v, axis.values))
        return problems

    def lookup(self, table: str, **coords) -> float:
        """Value of ``table`` at ``coords``: exact on category axes, linear between grid points on numeric axes.

        A table marked ``interpolation: log`` is interpolated in the logarithm of its values.
        Raises :class:`OutsideGrid` when any coordinate is outside the grid; there is no extrapolation.
        """
        problems = self.check(table, **coords)
        if problems:
            raise problems[0]
        spec = self.tables[table]
        arr = self.array(table)
        log = spec.get("interpolation") == "log"
        if log:
            arr = np.log(arr)
        for axis in self.table_axes(table):
            v = coords[axis.name]
            if axis.numeric:
                grid = np.asarray(axis.values, dtype=float)
                x = float(np.clip(v, grid[0], grid[-1]))
                hi = int(np.searchsorted(grid, x, side="left"))
                hi = min(max(hi, 1), len(grid) - 1) if len(grid) > 1 else 0
                if len(grid) == 1:
                    arr = arr[0]
                else:
                    lo = hi - 1
                    w = (x - grid[lo]) / (grid[hi] - grid[lo])
                    arr = arr[lo] * (1.0 - w) + arr[hi] * w
            else:
                arr = arr[axis.values.index(v)]
        out = float(arr)
        return float(np.exp(out)) if log else out

    def assumptions(self) -> list[dict]:
        return list(self.doc.get("assumptions", []))


@lru_cache(maxsize=None)
def _load_envelope(path: str) -> Envelope:
    return Envelope(read_yaml(path))


def clear_caches() -> None:
    _load_envelope.cache_clear()
    _inputs_cached.cache_clear()


def _plain(node: Any) -> Any:
    """Convert numpy types to plain Python and round floats so that the files are stable and short."""
    if isinstance(node, np.ndarray):
        return _plain(node.tolist())
    if isinstance(node, (np.floating, float)):
        f = float(node)
        if f != f or f in (float("inf"), float("-inf")):
            return None
        return float(f"{f:.5g}")
    if isinstance(node, (np.integer,)):
        return int(node)
    if isinstance(node, dict):
        return {str(k): _plain(v) for k, v in node.items()}
    if isinstance(node, (list, tuple)):
        return [_plain(v) for v in node]
    return node


def build_envelope(
    envelope_id: str,
    title: dict[str, str],
    model: dict[str, str],
    axes: list[Axis],
    tables: dict[str, dict],
    assumptions: list[dict],
    module: str,
    version: int = 1,
    second_check: dict[str, str] | None = None,
) -> dict:
    """Assemble the dictionary written to data/envelope/<id>.yaml."""
    doc = {
        "schema": ENVELOPE_SCHEMA,
        "id": envelope_id,
        "title": title,
        "status": "analysis",
        "status_note": {
            "en": "Analysis only. The platform is qualified only when a qualification unit has been built and tested.",
            "fr": "Analyse seulement. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.",
        },
        "provenance": {
            "source": {"title": f"GenCube envelope analysis {module}, model version {version}"},
            "confidence": "derived",
            "note": "Computed from the inputs in data/envelope/inputs and data/providers; each assumption below carries its own confidence.",
        },
        "model": model,
        "second_check": second_check or {},
        "assumptions": assumptions,
        "axes": [{"name": a.name, **({"unit": a.unit} if a.unit else {}), "values": a.values} for a in axes],
        "tables": tables,
    }
    return _plain(doc)


def write_envelope(doc: dict, root: str | Path | None = None, out_dir: str | Path | None = None) -> Path:
    directory = Path(out_dir) if out_dir else envelope_dir(root)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{doc['id']}.yaml"
    header = (
        f"# GenCube envelope table '{doc['id']}'. Written by python -m gencube.analysis run; do not edit by hand.\n"
        "# Analysis only: the platform is qualified only when a qualification unit has been built and tested.\n"
    )
    body = yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=200, default_flow_style=None)
    path.write_text(header + body, encoding="utf-8")
    clear_caches()
    return path


# ---------------------------------------------------------------------------------------------
# Results of a mission lookup


@dataclass
class Check:
    """One line of a margin report.

    ``status`` is one of ok, low (positive but under the policy), fail, unknown (an input is missing)
    and needs_analysis (outside the grid, or a class with no standard capacity).
    """

    key: str
    value: float | None = None
    unit: str = ""
    limit: float | None = None
    margin: float | None = None
    margin_unit: str = ""
    status: str = "unknown"
    confidence: str = "derived"
    params: dict = field(default_factory=dict)
    note_key: str | None = None

    def as_dict(self) -> dict:
        return _plain({
            "key": self.key, "value": self.value, "unit": self.unit, "limit": self.limit, "margin": self.margin,
            "margin_unit": self.margin_unit, "status": self.status, "confidence": self.confidence,
            "params": self.params, "note_key": self.note_key,
        })


@dataclass
class AnalysisResult:
    analysis: str
    inside: bool = True
    outside: list[dict] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    #: analyses the mission still needs, as (i18n key, params)
    needed: list[tuple[str, dict]] = field(default_factory=list)
    values: dict = field(default_factory=dict)
    #: True when an input the lookup needs is not stated: the result is unknown, which is different from outside the grid
    missing_input: bool = False

    #: need keys that name an input the mission does not state
    MISSING_INPUT_KEYS = ("need.orbit_ltan", "need.orbit_undecided", "need.orbit_altitude")

    def need_input(self, key: str, **params) -> None:
        """Record a missing input: the result is unknown and the message says what to define."""
        self.inside = False
        self.missing_input = True
        self.need(key, **params)

    def no_table_entry(self, key: str, **params) -> None:
        """A lookup that cannot be made: a missing input gives unknown, anything else needs an analysis."""
        if key in self.MISSING_INPUT_KEYS:
            self.need_input(key, **params)
        else:
            self.inside = False
            self.need(key, **params)

    def add_outside(self, exc: OutsideGrid) -> None:
        self.inside = False
        entry = exc.as_dict()
        if entry not in self.outside:
            self.outside.append(entry)

    def need(self, key: str, **params) -> None:
        if (key, params) not in self.needed:
            self.needed.append((key, params))

    @property
    def worst(self) -> str:
        order = ["fail", "needs_analysis", "unknown", "low", "ok"]
        found = {c.status for c in self.checks}
        if self.missing_input:
            found.add("unknown")
        if not self.inside and (self.outside or not self.missing_input):
            found.add("needs_analysis")
        for status in order:
            if status in found:
                return status
        return "ok"

    def as_dict(self) -> dict:
        return _plain({
            "analysis": self.analysis, "inside_grid": self.inside, "missing_input": self.missing_input, "outside": self.outside, "status": self.worst,
            "checks": [c.as_dict() for c in self.checks],
            "needed": [{"key": k, "params": p} for k, p in self.needed],
            "values": self.values,
        })


def margin_status(margin: float | None, policy: float = 0.0) -> str:
    if margin is None:
        return "unknown"
    if margin < 0:
        return "fail"
    return "ok" if margin >= policy else "low"
