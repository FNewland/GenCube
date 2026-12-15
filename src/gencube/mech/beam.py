"""Euler-Bernoulli beam with lumped masses, by finite elements. Used for the rod-and-spacer column between ties.

Closed forms for the simple cases are given beside it, so every numerical result has a check.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.linalg import eigh


@dataclass
class BeamResult:
    frequencies_hz: np.ndarray
    max_moment: float        # N.m under the static load case
    max_deflection: float    # m
    reactions: tuple[float, float]  # N at the two ends
    moment_at: np.ndarray    # N.m at the nodes
    nodes: np.ndarray        # m


def _element(ei: float, le: float, mu: float, p_axial: float):
    k = ei / le**3 * np.array([[12, 6 * le, -12, 6 * le], [6 * le, 4 * le**2, -6 * le, 2 * le**2],
                               [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le**2, -6 * le, 4 * le**2]])
    m = mu * le / 420.0 * np.array([[156, 22 * le, 54, -13 * le], [22 * le, 4 * le**2, 13 * le, -3 * le**2],
                                    [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le**2, -22 * le, 4 * le**2]])
    kg = p_axial / (30.0 * le) * np.array([[36, 3 * le, -36, 3 * le], [3 * le, 4 * le**2, -3 * le, -le**2],
                                           [-36, -3 * le, 36, -3 * le], [3 * le, -le**2, -3 * le, 4 * le**2]])
    return k - kg, m


def solve_beam(length: float, ei: float, *, masses: list[tuple[float, float]] | None = None, mu: float = 0.0,
               ends: str = "pinned", axial_compression: float = 0.0, acceleration: float = 0.0,
               elements: int = 60, modes: int = 2) -> BeamResult:
    """Beam of ``length`` and bending stiffness ``ei`` with point ``masses`` [(position, kg)] and line mass ``mu``.

    ``ends`` is ``pinned`` or ``fixed``. ``axial_compression`` (N) lowers the stiffness. The static case is a
    uniform lateral ``acceleration`` (m/s^2) acting on every mass.
    """
    masses = [(float(x), float(m)) for x, m in (masses or [])]
    for x, _ in masses:
        if not -1e-9 <= x <= length + 1e-9:
            raise ValueError("a mass lies outside the span")
    # mesh with a node at every mass
    # base nodes that fall very close to a mass node are dropped, so no element is short enough to spoil the conditioning
    mass_x = sorted({min(max(x, 0.0), length) for x, _ in masses})
    step = length / elements
    base = [x for x in np.linspace(0.0, length, elements + 1) if all(abs(x - mx) > 0.25 * step for mx in mass_x)]
    merged: list[float] = []
    for x in sorted(set(base) | set(mass_x) | {0.0, length}):
        if merged and x - merged[-1] < 1e-9 * length:
            continue
        merged.append(float(x))
    nodes = np.array(merged)
    n = nodes.size
    k = np.zeros((2 * n, 2 * n))
    m = np.zeros((2 * n, 2 * n))
    for e in range(n - 1):
        ke, me = _element(ei, nodes[e + 1] - nodes[e], mu, axial_compression)
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        k[np.ix_(idx, idx)] += ke
        m[np.ix_(idx, idx)] += me
    load = np.zeros(2 * n)
    for x, mass in masses:
        i = int(np.argmin(np.abs(nodes - x)))
        m[2 * i, 2 * i] += mass
        load[2 * i] += mass * acceleration
    if mu and acceleration:
        for e in range(n - 1):
            le = nodes[e + 1] - nodes[e]
            w = mu * acceleration
            load[[2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]] += w * le * np.array([0.5, le / 12.0, 0.5, -le / 12.0])
    fixed = [0, 2 * (n - 1)] if ends == "pinned" else [0, 1, 2 * (n - 1), 2 * (n - 1) + 1]
    if ends not in ("pinned", "fixed"):
        raise ValueError("ends must be pinned or fixed")
    free = [i for i in range(2 * n) if i not in fixed]
    kf, mf = k[np.ix_(free, free)], m[np.ix_(free, free)]
    if mu > 0:
        vals = eigh(kf, mf, eigvals_only=True, subset_by_index=[0, min(modes, len(free)) - 1])
        freqs = np.sqrt(np.clip(vals, 0, None)) / (2 * math.pi)
    elif np.trace(mf) > 0:
        # massless beam: condense the stiffness onto the degrees of freedom that carry a mass (exact here)
        diag = np.diag(mf)
        mi = [i for i in range(len(free)) if diag[i] > 0]
        si = [i for i in range(len(free)) if diag[i] <= 0]
        kc = kf[np.ix_(mi, mi)] - kf[np.ix_(mi, si)] @ np.linalg.solve(kf[np.ix_(si, si)], kf[np.ix_(si, mi)])
        vals = eigh((kc + kc.T) / 2, np.diag(diag[mi]), eigvals_only=True)
        freqs = np.sqrt(np.clip(vals[:modes], 0, None)) / (2 * math.pi)
    else:
        freqs = np.array([math.inf])
    u = np.zeros(2 * n)
    if acceleration:
        u[free] = np.linalg.solve(kf, load[free])
    resid = k @ u - load
    # nodal moments from element end forces (exact at nodes for nodal loads)
    mom = np.zeros(n)
    for e in range(n - 1):
        le = nodes[e + 1] - nodes[e]
        ke, _ = _element(ei, le, 0.0, axial_compression)
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        fe = ke @ u[idx]
        if mu and acceleration:
            fe = fe - mu * acceleration * le * np.array([0.5, le / 12.0, 0.5, -le / 12.0])
        mom[e] = max(abs(mom[e]), abs(fe[1]))
        mom[e + 1] = max(abs(mom[e + 1]), abs(fe[3]))
    return BeamResult(frequencies_hz=freqs, max_moment=float(mom.max()), max_deflection=float(np.abs(u[0::2]).max()),
                      reactions=(float(-resid[0]), float(-resid[2 * (n - 1)])), moment_at=mom, nodes=nodes)


# -- closed forms ---------------------------------------------------------------------------------

def f_uniform(length: float, ei: float, mu: float, ends: str = "pinned") -> float:
    """First mode of a uniform beam: (lambda^2 / 2 pi) sqrt(EI / (mu L^4)), lambda^2 = pi^2 pinned, 22.373 fixed."""
    lam2 = math.pi**2 if ends == "pinned" else 22.3733
    return lam2 / (2 * math.pi) * math.sqrt(ei / (mu * length**4))


def f_central_mass(length: float, ei: float, mass: float, ends: str = "pinned") -> float:
    """First mode of a massless beam with one mass at mid-span: stiffness 48 EI / L^3 pinned, 192 EI / L^3 fixed."""
    kk = (48.0 if ends == "pinned" else 192.0) * ei / length**3
    return math.sqrt(kk / mass) / (2 * math.pi)


def euler_load(length: float, ei: float, ends: str = "pinned") -> float:
    return math.pi**2 * ei / (length if ends == "pinned" else length / 2.0) ** 2


def pinned_moment_point_loads(length: float, loads: list[tuple[float, float]]) -> float:
    """Largest bending moment of a simply supported beam under point loads [(position, N)], by statics."""
    if not loads:
        return 0.0
    ra = sum(p * (length - x) / length for x, p in loads)
    best = 0.0
    for xs, _ in loads:
        mom = ra * xs - sum(p * (xs - x) for x, p in loads if x < xs)
        best = max(best, abs(mom))
    return best


def pinned_flexibility(length: float, ei: float, x: float) -> float:
    """Deflection at x of a simply supported beam under a unit load at x: x^2 (L - x)^2 / (3 EI L)."""
    return x**2 * (length - x) ** 2 / (3.0 * ei * length)
