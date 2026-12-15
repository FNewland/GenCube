"""English and French texts of ``gencube.hw``.

``t(key, lang, **params)`` uses the core's ``make_translator`` when the core offers it, so core texts
stay reachable; otherwise a local function with the same signature reads the two files beside this module.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

LANGS = ("en", "fr")
_DIR = Path(__file__).parent

try:
    from gencube.core.i18n import make_translator

    t = make_translator(_DIR)
    catalogue = t.catalogue
except ImportError:  # an older core without make_translator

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
        if lang not in LANGS:
            raise ValueError(f"unsupported language {lang!r}; use one of {LANGS}")
        with open(_DIR / f"{lang}.yaml", encoding="utf-8") as fh:
            return _flatten(yaml.safe_load(fh) or {})

    def t(key: str, lang: str = "en", **params) -> str:
        texts = catalogue(lang)
        if key not in texts:
            raise KeyError(f"i18n key {key!r} is not in the {lang} catalogue")
        return texts[key].format(**params)
