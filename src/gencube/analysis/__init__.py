"""GenCube envelope analyses: orbit, power, thermal, link, lifetime and disposal, radiation, stack structure.

Each analysis has a documented model, a grid runner that writes a table under ``data/envelope/`` and a
lookup that returns margins for a mission inside the grid and names the analysis needed outside it.
The tables are analysis. The platform is qualified only when a qualification unit has been built and tested.
"""

from .common import AnalysisResult, Check, Envelope, OutsideGrid
from .design import Quantity, ResolvedDesign, ResolvedPart, load_engineering, resolve
from .envelope import ANALYSES, check, run

__all__ = ["ANALYSES", "AnalysisResult", "Check", "Envelope", "OutsideGrid", "Quantity", "ResolvedDesign", "ResolvedPart",
           "check", "load_engineering", "resolve", "run"]
