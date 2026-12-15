"""Message catalogue of the spectrum package (English and French), from the core ``make_translator``."""

from pathlib import Path

from gencube.core.i18n import LANGS, make_translator

t = make_translator(Path(__file__).parent)
catalogue = t.catalogue

__all__ = ["LANGS", "catalogue", "t"]
