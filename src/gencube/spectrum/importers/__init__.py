"""Importers of occupancy data from files the user downloads. Nothing is fetched from the network.

Each importer returns a list of :class:`Occupancy` records. ``IMPORTERS`` maps a source name
to its reader; ``load_formats`` returns the format notes of ``data/spectrum/import_formats.yaml``.
"""

from __future__ import annotations

from .base import ImportProblem, Occupancy, load_formats
from .iaru import read_iaru
from .ised import read_ised
from .itu import read_itu
from .satnogs import read_satnogs

IMPORTERS = {"satnogs": read_satnogs, "ised": read_ised, "itu": read_itu, "iaru": read_iaru}

__all__ = ["IMPORTERS", "ImportProblem", "Occupancy", "load_formats", "read_iaru", "read_ised", "read_itu", "read_satnogs"]
