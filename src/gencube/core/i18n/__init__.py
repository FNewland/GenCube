"""Message catalogue in English and French.

``t("check.i2c_clash", "fr", address="0x20")`` returns the French text. Catalogues are
the YAML files beside this module. Keys are English, dotted, and identical in both files.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

LANGS = ("en", "fr")
_DIR = Path(__file__).parent


def _flatten(node, prefix=""):
    out = {}
    for key, value in node.items():
        name = f"{prefix}{key}"
        if isinstance(value, dict):
            out.update(_flatten(value, name + "."))
        else:
            out[name] = str(value)
    return out


@lru_cache(maxsize=None)
def catalogue(lang: str) -> dict[str, str]:
    """Return the flat key-to-text mapping of one language."""
    if lang not in LANGS:
        raise ValueError(f"unsupported language {lang!r}; use one of {LANGS}")
    with open(_DIR / f"{lang}.yaml", encoding="utf-8") as fh:
        return _flatten(yaml.safe_load(fh) or {})


def has(key: str, lang: str = "en") -> bool:
    return key in catalogue(lang)


def t(key: str, lang: str = "en", **params) -> str:
    """Translate ``key`` into ``lang`` and fill in ``params``. An unknown key raises KeyError."""
    texts = catalogue(lang)
    if key not in texts:
        raise KeyError(f"i18n key {key!r} is not in the {lang} catalogue")
    try:
        return texts[key].format(**params)
    except (KeyError, IndexError) as exc:
        raise KeyError(f"i18n key {key!r} needs parameter {exc}") from exc


def make_translator(directory: str | Path):
    """Return a ``t(key, lang, **params)`` for another package's catalogue (``en.yaml`` and ``fr.yaml`` in ``directory``).

    A key missing from that catalogue is looked up in the core catalogue, so a package can reuse core texts.
    The returned function has ``catalogue(lang)`` and ``has(key, lang)`` attributes for parity tests.
    """
    folder = Path(directory)

    @lru_cache(maxsize=None)
    def local_catalogue(lang: str) -> dict[str, str]:
        if lang not in LANGS:
            raise ValueError(f"unsupported language {lang!r}; use one of {LANGS}")
        with open(folder / f"{lang}.yaml", encoding="utf-8") as fh:
            return _flatten(yaml.safe_load(fh) or {})

    def translate(key: str, lang: str = "en", **params) -> str:
        texts = local_catalogue(lang)
        if key not in texts:
            return t(key, lang, **params)
        try:
            return texts[key].format(**params)
        except (KeyError, IndexError) as exc:
            raise KeyError(f"i18n key {key!r} needs parameter {exc}") from exc

    translate.catalogue = local_catalogue
    translate.has = lambda key, lang="en": key in local_catalogue(lang) or has(key, lang)
    return translate
