"""Emission designator calculator.

``designator("GMSK", 9600)`` returns the necessary bandwidth from the formula of
Recommendation ITU-R SM.1138 that fits the modulation, written as the four-character
bandwidth of Radio Regulations Appendix 1 followed by the class symbols. Each result names
the formula, its terms, its source and the confidence of the record in
``data/spectrum/emission_formulas.yaml``. The result is a starting value for a filing.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

from gencube.core import find_repo_root, read_yaml

SCHEMA = "gencube.emission_formulas/1"


class EmissionError(ValueError):
    """The calculation lacks an input or does not know the modulation. ``key`` is an i18n key."""

    def __init__(self, key: str, **params):
        super().__init__(key)
        self.key, self.params = key, params


@dataclass
class EmissionResult:
    modulation: str
    designator: str
    bandwidth_hz: float
    bandwidth_code: str
    emission_class: str
    formula: str
    terms: dict[str, float]
    source: str
    source_url: str | None
    confidence: str
    note: dict[str, str]
    description: dict[str, str] = field(default_factory=dict)

    def as_dict(self) -> dict:
        return asdict(self)


@lru_cache(maxsize=None)
def _table(root: str) -> dict:
    path = Path(root) / "data" / "spectrum" / "emission_formulas.yaml"
    raw = read_yaml(path)
    if raw.get("schema") != SCHEMA:
        raise ValueError(f"{path}: expected schema {SCHEMA}")
    return raw


def formulas(root: str | Path | None = None) -> dict:
    return _table(str(Path(root) if root else find_repo_root()))


def modulations(root: str | Path | None = None) -> list[str]:
    return sorted(formulas(root)["modulations"])


def format_bandwidth(bandwidth_hz: float) -> str:
    """Write a bandwidth as three numerals and a letter in the place of the decimal point, rounded up."""
    if not bandwidth_hz or bandwidth_hz <= 0:
        raise EmissionError("emission.error.bandwidth")
    value, letter = float(bandwidth_hz), "H"
    for unit in ("K", "M", "G"):
        if value >= 1000:
            value, letter = value / 1000.0, unit
    if value >= 1000:
        raise EmissionError("emission.error.bandwidth")
    # round up to three significant figures
    digits = 0 if value >= 100 else 1 if value >= 10 else 2
    scaled = math.ceil(round(value * 10**digits, 6)) / 10**digits
    if scaled >= 1000 and letter != "G":  # 999.6 kHz rounds up into the next unit
        return format_bandwidth(scaled * {"H": 1, "K": 1e3, "M": 1e6}[letter])
    if digits == 0:
        return f"{int(scaled)}{letter}"
    whole, frac = f"{scaled:.{digits}f}".split(".")
    if letter == "H" and float(frac) == 0 and len(whole) == 3:
        return f"{whole}H"
    return f"{whole}{letter}{frac}"


def parse_bandwidth(code: str) -> float:
    """Bandwidth in Hz of a four-character bandwidth code such as 15K4."""
    code = code.strip().upper()[:4]
    for letter, mult in (("H", 1.0), ("K", 1e3), ("M", 1e6), ("G", 1e9)):
        if letter in code:
            whole, _, frac = code.partition(letter)
            return float(f"{whole or 0}.{frac or 0}") * mult
    raise EmissionError("emission.error.bandwidth")


def necessary_bandwidth(
    modulation: str,
    data_rate_bps: float | None,
    *,
    deviation_hz: float | None = None,
    coding_rate: float | None = None,
    max_modulation_hz: float | None = None,
    k: float | None = None,
    root: str | Path | None = None,
) -> EmissionResult:
    table = formulas(root)
    name = modulation.strip().upper().replace("-", "")
    if name == "FSK":
        name = "2FSK"
    entry = table["modulations"].get(name)
    if entry is None:
        raise EmissionError("emission.error.modulation", modulation=modulation, known=", ".join(sorted(table["modulations"])))
    rule = table["formulas"][entry["formula"]]
    needs = rule["needs"]
    if "rate" in needs and not data_rate_bps:
        raise EmissionError("emission.error.needs", modulation=name, what="data_rate_bps")
    if "deviation" in needs and deviation_hz is None:
        raise EmissionError("emission.error.needs", modulation=name, what="deviation_hz")
    if "max_modulation" in needs and max_modulation_hz is None:
        raise EmissionError("emission.error.needs", modulation=name, what="max_modulation_hz")
    if coding_rate is not None and not 0 < coding_rate <= 1:
        raise EmissionError("emission.error.coding_rate")
    factor = float(k) if k is not None else float(rule["k_default"])
    rate = (data_rate_bps or 0.0) / (coding_rate or 1.0)
    states = int(entry["states"])
    kind = entry["formula"]
    if kind == "fsk":
        terms = {"B": rate, "M": rate / 2, "D": float(deviation_hz), "K": factor}
        bn = 2 * terms["M"] + 2 * terms["D"] * factor
    elif kind == "msk":
        terms = {"B": rate, "M": rate / 2, "D": rate / 4, "K": factor}
        bn = 2 * terms["M"] + 2 * terms["D"] * factor
    elif kind == "psk":
        terms = {"R": rate, "S": states, "K": factor}
        bn = 2 * rate * factor / math.log2(states)
    else:  # fm_subcarrier
        terms = {"M": float(max_modulation_hz), "D": float(deviation_hz), "K": factor}
        bn = 2 * terms["M"] + 2 * terms["D"] * factor
    code = format_bandwidth(bn)
    src = table["provenance"]["source"]
    return EmissionResult(
        modulation=name,
        designator=code + entry["class"],
        bandwidth_hz=bn,
        bandwidth_code=code,
        emission_class=entry["class"],
        formula=rule["expression"],
        terms=terms,
        source=f"{src['title']}, {src['rev']}",
        source_url=src.get("url"),
        confidence=rule["confidence"],
        note=dict(rule["note"]),
        description=dict(entry["description"]),
    )


def designator(modulation: str, data_rate_bps: float | None, **kwargs) -> str:
    return necessary_bandwidth(modulation, data_rate_bps, **kwargs).designator
