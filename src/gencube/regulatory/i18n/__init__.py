"""Message catalogue of the regulatory package, in English and French.

``t`` comes from the core ``make_translator``: same signature as the core ``t()``, with the
core catalogue as fallback.
"""

from __future__ import annotations

from pathlib import Path

from gencube.core.i18n import LANGS, make_translator

t = make_translator(Path(__file__).parent)
catalogue = t.catalogue


def notice(lang: str = "en") -> str:
    """The legal notice carried by every output with licensing or export content."""
    return t("notice.text", lang)


def notice_both() -> str:
    return notice("en") + "\n\n" + notice("fr")
