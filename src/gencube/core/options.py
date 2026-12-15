"""Applying option-sheet choices to a part record."""

from __future__ import annotations

from .errors import DataError
from .io import deep_merge
from .part import PartRecord
from .store import private_values
from .values import Provenance
from .vocab import Tier


def apply_options(part: PartRecord, chosen: dict[str, str] | None = None) -> PartRecord:
    """Return the part as ordered: each option's chosen (or default) choice patched onto the record.

    An option with no chosen choice and no default is left unapplied. Values that a
    patch introduces take the most restrictive tier present in the record.
    """
    chosen = dict(chosen or {})
    unknown = sorted(set(chosen) - set(part.options))
    if unknown:
        raise DataError("error.unknown_option", part=part.id, option=", ".join(unknown), known=", ".join(part.options) or "-")
    raw = part.model_dump(by_alias=True, mode="json", exclude_none=True)
    applied = False
    for name, option in part.options.items():
        choice = chosen.get(name, option.default)
        if choice is None:
            continue
        if choice not in option.choices:
            raise DataError("error.unknown_choice", part=part.id, option=name, choice=choice, known=", ".join(option.choices))
        patch = option.choices[choice].patch
        if patch:
            raw = deep_merge(raw, patch)
            applied = True
    if not applied:
        return part
    result = PartRecord.model_validate(raw)
    fallback = Tier.private if private_values(part) else Tier.public
    _fill_tier(result, fallback)
    return result


def _fill_tier(node, tier: Tier) -> None:
    from pydantic import BaseModel

    if isinstance(node, Provenance) and node.tier is None:
        object.__setattr__(node, "tier", tier)
    if isinstance(node, BaseModel):
        for name in type(node).model_fields:
            _fill_tier(getattr(node, name), tier)
    elif isinstance(node, dict):
        for value in node.values():
            _fill_tier(value, tier)
    elif isinstance(node, list):
        for value in node:
            _fill_tier(value, tier)
