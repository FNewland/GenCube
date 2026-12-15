"""Message catalogues of the engineering packages, in English and French.

Same signature as ``gencube.core.i18n.t``. The core function reads only its own
directory, so the analysis and generate packages keep their catalogues beside their
code and read them through this small wrapper.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

LANGS = ("en", "fr")


def _flatten(node, prefix=""):
    out = {}
    for key, value in (node or {}).items():
        name = f"{prefix}{key}"
        if isinstance(value, dict):
            out.update(_flatten(value, name + "."))
        else:
            out[name] = str(value)
    return out


@lru_cache(maxsize=None)
def load_catalogue(directory: str, lang: str) -> dict[str, str]:
    if lang not in LANGS:
        raise ValueError(f"unsupported language {lang!r}; use one of {LANGS}")
    with open(Path(directory) / f"{lang}.yaml", encoding="utf-8") as fh:
        return _flatten(yaml.safe_load(fh))


class Translator:
    """Callable ``t(key, lang, **params)`` bound to one catalogue directory."""

    def __init__(self, directory: str | Path):
        self.directory = str(directory)

    def catalogue(self, lang: str) -> dict[str, str]:
        return load_catalogue(self.directory, lang)

    def has(self, key: str, lang: str = "en") -> bool:
        return key in self.catalogue(lang)

    def __call__(self, key: str, lang: str = "en", **params) -> str:
        texts = self.catalogue(lang)
        if key not in texts:
            raise KeyError(f"i18n key {key!r} is not in the {lang} catalogue of {self.directory}")
        try:
            return texts[key].format(**params)
        except (KeyError, IndexError) as exc:
            raise KeyError(f"i18n key {key!r} needs parameter {exc}") from exc

    def both(self, key: str, **params) -> dict[str, str]:
        """The text in every language, for data files that carry both."""
        return {lang: self(key, lang, **params) for lang in LANGS}


t = Translator(Path(__file__).parent)


def number(value, digits: int = 2, lang: str = "en") -> str:
    """Format a number for a document: decimal comma and narrow no-break thousands space in French."""
    if value is None:
        return "?"
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return str(value)
    text = f"{value:,.{digits}f}"
    if lang == "fr":
        text = text.replace(",", " ").replace(".", ",")
    else:
        text = text.replace(",", " ")
    return text
