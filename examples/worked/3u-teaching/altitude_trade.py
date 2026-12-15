"""Decay time against altitude for the worked example, from the lifetime table of gencube.analysis.

Temps de décroissance selon l'altitude pour l'exemple détaillé, lu dans la table de durée de vie de gencube.analysis.

Usage: python3 altitude_trade.py DESIGN_REPORT ENGINEERING

The script computes nothing of its own. It resolves the design as `gencube analysis check` does, takes the mass with
contingency and the ballistic coefficient from gencube.analysis, and looks the decay time up in data/envelope/lifetime.yaml
at several altitudes. Between two altitudes of the grid the table is interpolated, as in every lookup.
"""

from __future__ import annotations

import sys

from gencube.analysis import envelope, lifetime, resolve
from gencube.analysis.common import Envelope, inputs

ALTITUDES_KM = (400, 425, 450, 460, 475, 500, 525, 550)


def main(argv: list[str]) -> int:
    design = resolve(argv[0], argv[1])
    mass_kg, unknown = envelope.predicted_mass_kg(design)
    if unknown or mass_kg is None:
        print("unknown: no mass for / inconnu : pas de masse pour " + ", ".join(unknown))
        return 1
    ballistic, _ = lifetime.ballistic_coefficient(design, None, mass_kg)
    table = Envelope.load("lifetime")
    limit = inputs("lifetime")["rules"]["D10_deorbit_years_after_end_of_life"]
    planned = design.orbit.get("lifetime_years")
    grid = set(table.axes["altitude_km"].values)
    print("# Decay time against altitude, lookup in data/envelope/lifetime.yaml (analysis only)")
    print("# Temps de décroissance selon l'altitude, lu dans data/envelope/lifetime.yaml (analyse seulement)")
    print(f"# mass with contingency / masse avec provision : {mass_kg:.3f} kg")
    print(f"# ballistic coefficient / coefficient balistique : {ballistic:.1f} kg/m2")
    print(f"# disposal limit / limite de retrait : {limit:.1f} a; planned mission life / durée de mission prévue : {planned} a")
    print("# columns / colonnes : altitude km; grid point / point de grille; decay time in years at low, mean, high solar activity /")
    print("#   temps de décroissance en années à activité solaire faible, moyenne, forte; low <= limit; high >= planned life")
    for h in ALTITUDES_KM:
        life = {a: table.lookup("lifetime_years", altitude_km=h, ballistic_kg_m2=ballistic, activity=a) for a in ("low", "mean", "high")}
        mark = "*" if h == design.orbit.get("altitude_km") else " "
        print(f"{mark} {h:4d}  {'grid' if float(h) in grid else 'interp':6s}  {life['low']:6.2f}  {life['mean']:5.2f}  {life['high']:5.2f}"
              f"  {'yes/oui' if life['low'] <= limit else 'no/non ':7s}  {'yes/oui' if planned is not None and life['high'] >= planned else 'no/non'}")
    print("# * altitude of the mission file / altitude du fichier de mission")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
