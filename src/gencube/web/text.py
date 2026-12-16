"""Message catalogue of the web interface (``i18n/en.yaml`` and ``fr.yaml``), with the core catalogue as fallback."""

from __future__ import annotations

from pathlib import Path

from ..core.i18n import LANGS, make_translator

t = make_translator(Path(__file__).parent / "i18n")


def both(key: str, **params) -> dict[str, str]:
    """The text of ``key`` in every language."""
    return {lang: t(key, lang, **params) for lang in LANGS}


def each(fn) -> dict[str, str]:
    """Call ``fn(lang)`` for every language."""
    return {lang: fn(lang) for lang in LANGS}


def num(value, digits: int = 2, lang: str = "en") -> str:
    """A number as text: decimal comma in French, a thin space between thousands. None gives an empty text."""
    if value is None:
        return ""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return str(value)
    value = float(value)
    if value != value or value in (float("inf"), float("-inf")):
        return "∞" if value > 0 else ("-∞" if value < 0 else "?")
    text = f"{value:,.{digits}f}".replace(",", " ")
    return text.replace(".", ",") if lang == "fr" else text
