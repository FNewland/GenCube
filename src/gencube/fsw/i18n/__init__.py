"""Message catalogue of gencube.fsw, English and French (``en.yaml`` and ``fr.yaml`` beside this module).

``t`` comes from ``gencube.core.i18n.make_translator``: a key missing here is looked up in the core catalogue.
"""

from pathlib import Path

from gencube.core.i18n import LANGS, make_translator

t = make_translator(Path(__file__).parent)
catalogue = t.catalogue
has = t.has

__all__ = ["LANGS", "catalogue", "has", "t"]
