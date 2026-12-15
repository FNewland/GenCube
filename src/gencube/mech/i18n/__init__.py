"""Message catalogue of gencube.mech in English and French, through the core ``make_translator``.

A key missing here is looked up in the core catalogue.
"""

from __future__ import annotations

from pathlib import Path

from gencube.core.i18n import LANGS, make_translator

t = make_translator(Path(__file__).parent)
catalogue = t.catalogue


def text(value, lang: str = "en") -> str:
    """Pick the language of a ``{en: ..., fr: ...}`` mapping; a plain string is returned as it is."""
    if isinstance(value, dict):
        return str(value.get(lang) or value.get("en") or "")
    return "" if value is None else str(value)


__all__ = ["LANGS", "t", "catalogue", "text"]
