"""Values with provenance.

A recorded value may be written two ways in a file:

    mass: 100                         # bare; takes the record's default provenance
    mass: {value: 100, unit: g, confidence: confirmed, source: {title: Datasheet, rev: "32"}}

Both load as a :class:`Value`. A range is written ``[min, max]`` or as a mapping.
A value may also point at a value in another file: ``{ref: "part:some.id#mechanical.mass"}``.
"""

from __future__ import annotations

from typing import Any, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .vocab import Confidence, Tier

Scalar = Union[bool, int, float, str]
#: Text shown to users: one string, or one string per language ({en: ..., fr: ...}).
LocalText = Union[str, dict[str, str]]


def local(text: LocalText | None, lang: str = "en") -> str:
    """Pick the language version of a :data:`LocalText` (English when the language is absent)."""
    if text is None:
        return ""
    if isinstance(text, str):
        return text
    return text.get(lang) or text.get("en") or next(iter(text.values()), "")


class Model(BaseModel):
    """Base of every GenCube model: unknown keys are errors."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True, use_enum_values=False)


class Source(Model):
    """The document a value was read from."""

    title: str = Field(description="Title of the document, repository or page.")
    rev: str | None = Field(None, description="Revision, issue or date of the document.")
    url: str | None = Field(None, description="Where the document was found.")
    page: str | int | None = Field(None, description="Page, table or section holding the value.")
    licence: str | None = Field(None, description="Licence of the source, when it states one.")
    note: str | None = Field(None, description="Anything a reader needs to know about this source.")


class Provenance(Model):
    """Where a value came from and where it may be stored. Empty fields inherit the record default."""

    source: Source | None = Field(None, description="Source document. Inherits the record default when absent.")
    confidence: Confidence | None = Field(None, description="Trust level. Inherits the record default when absent.")
    tier: Tier | None = Field(None, description="public or private. Set by the loader from the store the value came from.")
    note: str | None = Field(None, description="Free remark on this value.")

    def merged_with(self, default: "Provenance | None") -> "Provenance":
        """Return the effective provenance: own fields first, then the default's."""
        d = default or Provenance()
        return Provenance(
            source=self.source or d.source,
            confidence=self.confidence or d.confidence or Confidence.unknown,
            tier=self.tier or d.tier or Tier.public,
            note=self.note,
        )


def _scalar_schema(object_schema: dict[str, Any], array_items: dict[str, Any] | None = None) -> dict[str, Any]:
    options: list[dict[str, Any]] = [object_schema, {"type": ["number", "string", "boolean"]}]
    if array_items is not None:
        options.append({"type": "array", "items": array_items})
    return {"anyOf": options}


class Value(Provenance):
    """One recorded value with its unit and provenance."""

    value: Scalar | list[Scalar] | None = Field(None, description="The value. null means unknown.")
    unit: str | None = Field(None, description="Unit of measure (SI symbol, or g, mm, degC, W, V, A, ohm).")
    ref: str | None = Field(
        None,
        description="Reference to a value in another file, as kind:id#dotted.path. The loader fills in the value.",
    )

    @model_validator(mode="before")
    @classmethod
    def _wrap_bare(cls, data: Any) -> Any:
        if isinstance(data, dict) or isinstance(data, Value):
            return data
        return {"value": data}

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        return _scalar_schema(handler(core_schema), {"type": ["number", "string", "boolean"]})

    @property
    def known(self) -> bool:
        return self.value is not None


class Range(Provenance):
    """A minimum and a maximum with provenance. Either end may be unknown."""

    min: float | None = Field(None, description="Lower limit. null means unknown.")
    max: float | None = Field(None, description="Upper limit. null means unknown.")
    unit: str | None = Field(None, description="Unit of both limits.")
    ref: str | None = Field(None, description="Reference to a range in another file, as kind:id#dotted.path.")

    @model_validator(mode="before")
    @classmethod
    def _wrap_pair(cls, data: Any) -> Any:
        if isinstance(data, (list, tuple)) and len(data) == 2:
            return {"min": data[0], "max": data[1]}
        return data

    @classmethod
    def __get_pydantic_json_schema__(cls, core_schema, handler):
        pair = {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": ["number", "null"]}}
        return {"anyOf": [handler(core_schema), pair]}

    @property
    def known(self) -> bool:
        return self.min is not None and self.max is not None

    def contains(self, other: "Range") -> bool | None:
        """True when ``other`` lies inside this range; None when either is not fully known."""
        if not (self.known and other.known):
            return None
        return self.min <= other.min and other.max <= self.max
