"""Board first mode: thin-plate Ritz model of a PC/104 board held at its four mounting holes.

The plate has free edges. Each hole is either a point support (lower bound: the pad is
free to rotate) or a clamped pad (upper bound: deflection held to zero on the spacer
footprint, which also holds the slope). The stack connector, component stiffness and the
neighbouring boards are left out. Status: analysis only, unbuilt, unverified.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from numpy.polynomial import legendre as _leg
from scipy.linalg import eigh, null_space

from .data import load, material

#: frequency parameter of a square plate with free edges on four corner points, Poisson 0.3
#: (Leissa, Vibration of Plates, NASA SP-160; general background, confidence assumed)
LAMBDA_CORNER_SUPPORTED_SQUARE = 7.12
CLAMPED_PAD_DEGREE = 19


@dataclass
class PlateModel:
    """A rectangular plate ``a`` by ``b`` (metres) with supports and masses in plate coordinates."""

    a: float
    b: float
    thickness: float
    youngs_modulus: float
    poisson: float
    density: float
    supports: list[tuple[float, float]]
    pad_radius: float = 0.0          # 0 = point supports; > 0 = clamped pads of this radius
    added_mass_uniform: float = 0.0  # kg spread evenly over the plate
    point_masses: list[tuple[float, float, float]] = field(default_factory=list)  # (x, y, kg)
    degree: int = 9
    pad_points: int = 8

    @property
    def rigidity(self) -> float:
        return self.youngs_modulus * self.thickness**3 / (12.0 * (1.0 - self.poisson**2))

    @property
    def plate_mass(self) -> float:
        return self.density * self.thickness * self.a * self.b

    @property
    def total_mass(self) -> float:
        return self.plate_mass + self.added_mass_uniform + sum(m for _, _, m in self.point_masses)

    # -- basis -------------------------------------------------------------------------------
    def _basis_1d(self, xi: np.ndarray, deriv: int) -> np.ndarray:
        """Legendre polynomials 0..degree (rows) at points xi in [-1, 1], differentiated ``deriv`` times."""
        n = self.degree + 1
        out = np.empty((n, xi.size))
        for i in range(n):
            c = np.zeros(i + 1)
            c[i] = 1.0
            out[i] = _leg.legval(xi, _leg.legder(c, deriv)) if deriv else _leg.legval(xi, c)
        return out

    def _phi(self, x: float, y: float) -> np.ndarray:
        px = self._basis_1d(np.array([2 * x / self.a - 1]), 0)[:, 0]
        py = self._basis_1d(np.array([2 * y / self.b - 1]), 0)[:, 0]
        return np.outer(px, py).ravel()

    def _constraint_points(self) -> list[tuple[float, float]]:
        pts = list(self.supports)
        if self.pad_radius > 0:
            for (x, y) in self.supports:
                for k in range(self.pad_points):
                    ang = 2 * math.pi * k / self.pad_points
                    px, py = x + self.pad_radius * math.cos(ang), y + self.pad_radius * math.sin(ang)
                    if 0 <= px <= self.a and 0 <= py <= self.b:
                        pts.append((px, py))
        return pts

    def matrices(self) -> tuple[np.ndarray, np.ndarray]:
        """Stiffness and mass matrices in the full polynomial basis."""
        nq = self.degree + 4
        xi, w = _leg.leggauss(nq)
        p0, p1, p2 = (self._basis_1d(xi, d) for d in (0, 1, 2))
        sx, sy = 2.0 / self.a, 2.0 / self.b
        jac = (self.a / 2.0) * (self.b / 2.0)
        # 1-D integrals
        i00 = (p0 * w) @ p0.T
        i11 = (p1 * w) @ p1.T
        i22 = (p2 * w) @ p2.T
        i20 = (p2 * w) @ p0.T
        d, nu = self.rigidity, self.poisson
        kxx = np.kron(i22, i00) * sx**4
        kyy = np.kron(i00, i22) * sy**4
        kxy_cross = np.kron(i20, i20.T) * sx**2 * sy**2
        ktw = np.kron(i11, i11) * sx**2 * sy**2
        k = d * jac * (kxx + kyy + nu * (kxy_cross + kxy_cross.T) + 2 * (1 - nu) * ktw)
        areal = self.density * self.thickness + self.added_mass_uniform / (self.a * self.b)
        m = areal * jac * np.kron(i00, i00)
        for (x, y, mass) in self.point_masses:
            phi = self._phi(x, y)
            m = m + mass * np.outer(phi, phi)
        return k, m

    def modes(self, count: int = 3) -> np.ndarray:
        """First natural frequencies in Hz."""
        k, m = self.matrices()
        c = np.array([self._phi(x, y) for (x, y) in self._constraint_points()])
        z = null_space(c, rcond=1e-10)
        kr, mr = z.T @ k @ z, z.T @ m @ z
        kr, mr = (kr + kr.T) / 2, (mr + mr.T) / 2
        vals = eigh(kr, mr, eigvals_only=True, subset_by_index=[0, min(count, kr.shape[0]) - 1])
        vals = np.clip(vals, 0.0, None)
        return np.sqrt(vals) / (2 * math.pi)

    def first_mode(self) -> float:
        return float(self.modes(1)[0])


def corner_supported_square_closed_form(side: float, thickness: float, youngs_modulus: float, density: float, poisson: float = 0.3) -> float:
    """Closed form for a square plate on four corner points: f = lambda / (2 pi a^2) sqrt(D / (rho h))."""
    d = youngs_modulus * thickness**3 / (12 * (1 - poisson**2))
    return LAMBDA_CORNER_SUPPORTED_SQUARE / (2 * math.pi * side**2) * math.sqrt(d / (density * thickness))


def pc104_board(mass_kg: float | None = None, *, clamped_pads: bool = False, youngs_modulus_gpa: float | None = None,
                point_masses: list[tuple[float, float, float]] | None = None, degree: int | None = None) -> PlateModel:
    """The PC/104 board of the cage definition, with its real asymmetric hole positions.

    ``mass_kg`` is the total board mass; what exceeds the bare laminate is spread evenly.
    Point supports converge at degree 9. A clamped pad is a small feature for a polynomial basis:
    the value falls slowly as the degree rises (about 1 % from degree 19 to 21), so the clamped-pad
    figure is an upper estimate.
    """
    if degree is None:
        degree = CLAMPED_PAD_DEGREE if clamped_pads else 9
    cage = load("cage")
    fr4 = material("fr4")
    a, b = (v / 1000.0 for v in cage["board"]["outline_mm"])
    h = cage["board"]["thickness_mm"] / 1000.0
    model = PlateModel(
        a=a, b=b, thickness=h,
        youngs_modulus=(youngs_modulus_gpa or fr4["youngs_modulus_gpa"]) * 1e9,
        poisson=fr4["poisson"], density=fr4["density_kg_m3"],
        supports=[(x / 1000.0, y / 1000.0) for x, y in cage["board"]["holes_mm"]],
        pad_radius=(cage["spacer"]["outer_diameter_mm"] / 2000.0) if clamped_pads else 0.0,
        point_masses=list(point_masses or []), degree=degree,
    )
    if mass_kg is not None:
        extra = mass_kg - model.plate_mass - sum(m for _, _, m in model.point_masses)
        if extra < -1e-9:
            raise ValueError("board mass is below the mass of the bare laminate")
        model.added_mass_uniform = max(extra, 0.0)
    return model


@dataclass
class BoardModeResult:
    mass_g: float
    lower_hz: float          # point supports, low modulus
    upper_hz: float          # clamped pads, high modulus
    nominal_point_hz: float
    nominal_clamped_hz: float
    published_range_hz: tuple[float, float] = (270.0, 500.0)

    @property
    def overlaps_published(self) -> bool:
        return self.lower_hz <= self.published_range_hz[1] and self.upper_hz >= self.published_range_hz[0]


def board_mode(mass_g: float | None = None, modulus_range_gpa: tuple[float, float] = (17.0, 26.0)) -> BoardModeResult:
    """First mode of a PC/104 board of the given mass as a bracket between two idealised supports."""
    mass = None if mass_g is None else mass_g / 1000.0
    nominal_p = pc104_board(mass).first_mode()
    nominal_c = pc104_board(mass, clamped_pads=True).first_mode()
    lo = pc104_board(mass, youngs_modulus_gpa=modulus_range_gpa[0]).first_mode()
    hi = pc104_board(mass, clamped_pads=True, youngs_modulus_gpa=modulus_range_gpa[1]).first_mode()
    m = pc104_board(mass).total_mass * 1000.0
    return BoardModeResult(mass_g=m, lower_hz=lo, upper_hz=hi, nominal_point_hz=nominal_p, nominal_clamped_hz=nominal_c)


def steinberg_allowable_mm(board_edge_mm: float, component_length_mm: float, thickness_mm: float = 1.6,
                           component_constant: float = 1.0, position_factor: float = 1.0) -> float:
    """Steinberg three-sigma allowable board deflection, Z = 0.00022 B / (C h r sqrt(L)) in inches, returned in mm.

    The source rebuilt the square root from worked examples and calls the result a rough estimate
    (research note 10, A6.3). It is for about 20 million stress reversals.
    """
    inch = 25.4
    z = 0.00022 * (board_edge_mm / inch) / (component_constant * (thickness_mm / inch) * position_factor * math.sqrt(component_length_mm / inch))
    return z * inch


def tray_first_mode(thickness_mm: float, unit_mass_g: float, unit_xy_mm: tuple[float, float], material_name: str = "al6061-t6",
                    clamped_pads: bool = False) -> float:
    """First mode of a unit tray (a plate on the four cage holes) carrying its unit as a point mass.

    Point supports and a point mass make this a lower bound: the unit body stiffens the plate around its
    footprint and the clamped corners hold the slope. The connector window is left out (it removes little
    bending stiffness at the edge).
    """
    cage = load("cage")
    mat = material(material_name)
    a, b = (v / 1000.0 for v in cage["board"]["outline_mm"])
    model = PlateModel(
        a=a, b=b, thickness=thickness_mm / 1000.0, youngs_modulus=mat["youngs_modulus_gpa"] * 1e9, poisson=mat["poisson"],
        density=mat["density_kg_m3"], supports=[(x / 1000.0, y / 1000.0) for x, y in cage["board"]["holes_mm"]],
        pad_radius=(cage["spacer"]["outer_diameter_mm"] / 2000.0) if clamped_pads else 0.0,
        point_masses=[(unit_xy_mm[0] / 1000.0, unit_xy_mm[1] / 1000.0, unit_mass_g / 1000.0)],
        degree=CLAMPED_PAD_DEGREE if clamped_pads else 9,
    )
    return model.first_mode()
