"""Launch loads: random-vibration spectra, Miles' equation and the design acceleration."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .data import load, val

G0 = 9.80665


@dataclass(frozen=True)
class Spectrum:
    """An acceleration spectral density given by breakpoints joined by straight lines on log-log axes."""

    name: str
    points: tuple[tuple[float, float], ...]  # (Hz, g^2/Hz)

    def psd(self, f: float) -> float:
        """Level at frequency f in g^2/Hz. Outside the band the end value is held."""
        pts = self.points
        if f <= pts[0][0]:
            return pts[0][1]
        if f >= pts[-1][0]:
            return pts[-1][1]
        for (f1, p1), (f2, p2) in zip(pts, pts[1:]):
            if f1 <= f <= f2:
                if p1 == p2:
                    return p1
                slope = math.log(p2 / p1) / math.log(f2 / f1)
                return p1 * (f / f1) ** slope
        raise AssertionError("unreachable")

    def grms(self) -> float:
        """Overall level by the closed-form integral of each log-log segment."""
        total = 0.0
        for (f1, p1), (f2, p2) in zip(self.points, self.points[1:]):
            n = math.log(p2 / p1) / math.log(f2 / f1)
            if abs(n + 1.0) < 1e-9:
                total += p1 * f1 * math.log(f2 / f1)
            else:
                total += p1 * f1 / (n + 1.0) * ((f2 / f1) ** (n + 1.0) - 1.0)
        return math.sqrt(total)

    def grms_numerical(self, samples: int = 20000) -> float:
        """Overall level by trapezoid integration, as an independent check of :meth:`grms`."""
        f = np.geomspace(self.points[0][0], self.points[-1][0], samples)
        p = np.array([self.psd(x) for x in f])
        return float(math.sqrt(np.sum((p[1:] + p[:-1]) / 2.0 * np.diff(f))))


def spectrum(name: str | None = None) -> Spectrum:
    table = load("loads")
    name = name or table["design_case"]["spectrum"]
    entry = table["random"][name]
    points = entry.get("breakpoints_hz_g2hz")
    if points is None:
        # the spectrum is defined once, in the provider file named here; this table does not restate it
        import yaml

        from .data import repo_root

        with open(repo_root() / "data" / "providers" / f"{entry['breakpoints_from_provider']}.yaml", encoding="utf-8") as fh:
            points = yaml.safe_load(fh)["environments"]["random"]["psd_g2_hz"]
    return Spectrum(name, tuple((float(f), float(p)) for f, p in points))


#: Rounding rule for an overall random level in every GenCube output: computed from the breakpoints, one decimal.
GRMS_DECIMALS = 1


def miles_grms(f_n: float, q: float, psd_g2hz: float) -> float:
    """Miles' equation: rms response of a single-degree-of-freedom system to a flat spectrum."""
    return math.sqrt(math.pi / 2.0 * f_n * q * psd_g2hz)


def sdof_response_grms(f_n: float, q: float, spec: Spectrum, samples: int = 40000) -> float:
    """Rms absolute acceleration of a base-driven oscillator, integrated over the real spectrum.

    Independent check of Miles' equation: it agrees where the spectrum is flat around f_n.
    """
    f = np.geomspace(spec.points[0][0], spec.points[-1][0], samples)
    r = f / f_n
    zeta = 1.0 / (2.0 * q)
    h2 = (1.0 + (2 * zeta * r) ** 2) / ((1.0 - r**2) ** 2 + (2 * zeta * r) ** 2)
    p = np.array([spec.psd(x) for x in f]) * h2
    return float(math.sqrt(np.sum((p[1:] + p[:-1]) / 2.0 * np.diff(f))))


@dataclass(frozen=True)
class DesignAcceleration:
    f_n: float
    q: float
    quasi_static_g: float
    random_grms: float
    sigma: float
    combination: str

    @property
    def random_peak_g(self) -> float:
        return self.sigma * self.random_grms

    @property
    def total_g(self) -> float:
        if self.combination == "rss":
            return math.hypot(self.quasi_static_g, self.random_peak_g)
        return self.quasi_static_g + self.random_peak_g


def design_acceleration(f_n: float, q: float | None = None, *, spec: Spectrum | None = None,
                        combination: str | None = None, quasi_static_g: float | None = None) -> DesignAcceleration:
    """Design limit acceleration of an item whose first mode is f_n: quasi-static plus three-sigma random."""
    table = load("loads")
    case = table["design_case"]
    spec = spec or spectrum()
    q = float(val(case["q_stack_lateral"]) if q is None else q)
    qs = float(val(table["quasi_static"]["any_axis_g"]) if quasi_static_g is None else quasi_static_g)
    return DesignAcceleration(f_n=f_n, q=q, quasi_static_g=qs, random_grms=miles_grms(f_n, q, spec.psd(f_n)),
                              sigma=float(case["sigma"]), combination=combination or case["combination"])


def rigid_acceleration_g(spec: Spectrum | None = None) -> float:
    """Design acceleration of an item far stiffer than the band: quasi-static plus three times the overall input level."""
    table = load("loads")
    spec = spec or spectrum()
    return float(val(table["quasi_static"]["any_axis_g"])) + float(table["design_case"]["sigma"]) * spec.grms()


def factors() -> dict[str, float]:
    fos = load("loads")["factors_of_safety"]
    return {k: float(val(fos[k])) for k in ("yield", "ultimate", "gapping", "slip")}
