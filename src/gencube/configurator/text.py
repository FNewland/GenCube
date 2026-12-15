"""Message catalogue of the configurator (``i18n/en.yaml`` and ``fr.yaml``), with the core catalogue as fallback."""

from __future__ import annotations

from pathlib import Path

from ..core.i18n import LANGS, make_translator

t = make_translator(Path(__file__).parent / "i18n")


def both(key: str, **params) -> dict[str, str]:
    """The text of ``key`` in every language, for machine-readable reports."""
    return {lang: t(key, lang, **params) for lang in LANGS}


def fmt(value, lang: str = "en", digits: int = 1) -> str:
    """A number as text; French uses the decimal comma."""
    if value is None:
        return "?"
    if isinstance(value, (list, tuple)):
        return " x ".join(fmt(v, lang, digits) for v in value)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return str(value)
    text = f"{value:.{digits}f}"
    return text.replace(".", ",") if lang == "fr" else text
