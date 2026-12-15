"""Errors of the core. Each carries an i18n key so the CLI can print it in either language."""

from __future__ import annotations


class GencubeError(Exception):
    """Base error. ``key`` is an i18n key, ``params`` its parameters."""

    def __init__(self, key: str, **params):
        self.key = key
        self.params = params
        super().__init__(self.message("en"))

    def message(self, lang: str = "en") -> str:
        from .i18n import t

        return t(self.key, lang, **self.params)


class DataError(GencubeError):
    """A file is missing, malformed or fails validation."""


class RefError(GencubeError):
    """A ``{ref: ...}`` cannot be resolved."""


class TierError(GencubeError):
    """A private value was about to be written or read where only public data may be."""
