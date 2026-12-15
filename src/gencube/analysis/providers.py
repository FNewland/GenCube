"""Launch provider and standards tables of data/providers, and the arithmetic on vibration spectra."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

from .common import data_root, read_yaml

PROVIDER_SCHEMA = "gencube.provider/1"


def providers_dir(root=None) -> Path:
    return data_root(root) / "data" / "providers"


@lru_cache(maxsize=None)
def _load(path: str) -> dict:
    doc = read_yaml(path)
    if doc.get("schema") != PROVIDER_SCHEMA:
        raise ValueError(f"{path}: expected schema {PROVIDER_SCHEMA}")
    return doc


def load(provider_id: str, root=None) -> dict:
    return _load(str(providers_dir(root) / f"{provider_id}.yaml"))


def all_ids(root=None) -> list[str]:
    return sorted(p.stem for p in providers_dir(root).glob("*.yaml"))


def find(name: str | None, root=None) -> dict | None:
    """Find a launch provider or deployer file by id or alias (case-insensitive). None when there is no match."""
    if not name:
        return None
    key = str(name).strip().lower().replace("_", "-").replace(" ", "-")
    for pid in all_ids(root):
        doc = load(pid, root)
        if doc.get("kind") not in ("launch_provider", "deployer"):
            continue
        names = [pid] + [a.lower() for a in doc.get("aliases", [])]
        if key in names or any(key.startswith(n) for n in names):
            return doc
    return None


def levels_provider(doc: dict, root=None) -> dict:
    """The file that holds the environment levels: the provider itself, or the launcher it flows down."""
    if doc.get("levels_from"):
        return load(doc["levels_from"], root)
    return doc


#: Rounding rule for an overall random level in every GenCube output: computed from the breakpoints, one decimal.
GRMS_DECIMALS = 1


def grms_shown(points) -> float:
    """Overall level as GenCube states it: :func:`psd_grms` of the breakpoints, rounded to one decimal."""
    return round(psd_grms(points), GRMS_DECIMALS)


def psd_grms(points) -> float:
    """Overall level of a random vibration spectrum given as [frequency, ASD] breakpoints.

    Segments are straight lines on log-log axes (constant dB per octave), integrated in closed form.
    """
    pts = np.asarray(points, dtype=float)
    f, a = pts[:, 0], pts[:, 1]
    area = 0.0
    for i in range(len(f) - 1):
        if f[i + 1] <= f[i]:
            continue
        n = np.log(a[i + 1] / a[i]) / np.log(f[i + 1] / f[i])   # slope exponent
        if abs(n + 1.0) < 1e-9:
            area += a[i] * f[i] * np.log(f[i + 1] / f[i])
        else:
            area += a[i] * f[i] / (n + 1.0) * ((f[i + 1] / f[i]) ** (n + 1.0) - 1.0)
    return float(np.sqrt(area))


def psd_at(points, frequency_hz) -> np.ndarray:
    """ASD at a frequency by log-log interpolation; zero outside the band of the spectrum."""
    pts = np.asarray(points, dtype=float)
    fr = np.asarray(frequency_hz, dtype=float)
    out = np.exp(np.interp(np.log(np.clip(fr, 1e-9, None)), np.log(pts[:, 0]), np.log(pts[:, 1])))
    return np.where((fr < pts[0, 0]) | (fr > pts[-1, 0]), 0.0, out)


def psd_scaled(points, margin_db: float = 0.0, factor: float = 1.0) -> list[list[float]]:
    k = factor * 10.0 ** (margin_db / 10.0)
    return [[float(f), float(a) * k] for f, a in points]


def psd_envelope(*spectra) -> list[list[float]]:
    """Point-by-point maximum of several spectra over the union of their breakpoints, inside their common band."""
    freqs = sorted({float(f) for s in spectra for f, _ in s})
    lo = max(s[0][0] for s in spectra)
    hi = min(s[-1][0] for s in spectra)
    freqs = [f for f in freqs if lo <= f <= hi]
    return [[f, float(max(psd_at(s, f) for s in spectra))] for f in freqs]


def miles_grms(frequency_hz, q: float, asd) -> np.ndarray:
    """Miles' equation: response of a single-degree-of-freedom system to a flat spectrum, in g rms."""
    return np.sqrt(np.pi / 2.0 * np.asarray(frequency_hz, dtype=float) * q * np.asarray(asd, dtype=float))


def mass_limit_kg(size: str, provider: dict | None, root=None) -> tuple[float | None, str, str]:
    """Mass limit for a size: (value, source title, confidence). Falls back to the CDS typical maximum."""
    if provider and size in (provider.get("mass_limits_kg") or {}):
        src = provider["provenance"]["source"]
        return float(provider["mass_limits_kg"][size]), f"{src['title']} {src.get('rev', '')}".strip(), provider["provenance"]["confidence"]
    cds = load("standards", root)["standards"]["cds"]
    if size in cds["mass_limits_kg"]:
        return float(cds["mass_limits_kg"][size]), f"{cds['source']['title']} {cds['source']['rev']}", "extracted"
    return None, "", "unknown"
