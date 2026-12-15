"""Models and loader of the regulatory data files in ``data/regulatory``.

A filing definition (``gencube.filing/1``) lists every field of one filing: its label in
English and French, its type, whether it is generic to a GenCube platform, set per mission
or held by the organisation, the dotted path the value comes from, the source document
and clause, and the confidence of the record.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from gencube.core import find_repo_root, read_yaml
from gencube.core.errors import DataError

FILING_SCHEMA = "gencube.filing/1"
TIMELINES_SCHEMA = "gencube.regulatory_timelines/1"
PENDING_SCHEMA = "gencube.pending_law/1"
ROUTES_SCHEMA = "gencube.regulatory_routes/1"

Text = dict[str, str]
Confidence = Literal["confirmed", "extracted", "second_hand", "derived", "assumed", "unknown"]
FieldType = Literal["text", "long_text", "number", "date", "boolean", "choice", "list", "attachment", "signature"]
Scope = Literal["generic", "mission", "organisation"]
#: roots a ``from`` path may start with
ROOTS = ("mission", "organisation", "inputs", "computed")


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class SourceRef(_Model):
    title: str
    rev: str | None = None
    url: str | None = None
    clause: str | None = None
    note: str | None = None


class FieldDef(_Model):
    id: str
    label: Text
    type: FieldType
    scope: Scope = Field(description="generic to a GenCube platform, set per mission, or held by the organisation")
    from_: str | None = Field(None, alias="from", description="Dotted path of the value; null when the team writes the item")
    clause: str | None = None
    source: SourceRef | None = None
    confidence: Confidence | None = None
    when: str | None = None
    variant: str | None = None
    spectrum: str | None = Field(None, description="Which part of a frequency candidate fills this field")
    optional: bool = False
    note: Text | None = None


class GroupDef(_Model):
    id: str
    title: Text
    clause: str | None = None
    source: SourceRef | None = None
    variant: str | None = None
    fields: list[FieldDef]


class Applies(_Model):
    when: str
    note: Text | None = None


class Provenance(_Model):
    source: SourceRef
    confidence: Confidence


class Contact(_Model):
    purpose: Text
    email: str


class Variant(_Model):
    title: Text
    source: SourceRef | None = None
    open_point: Text | None = None
    limits: dict[str, float] = Field(default_factory=dict)
    rules: list[Text] = Field(default_factory=list)


class Rule(_Model):
    """One rule of the debris decision."""

    id: str
    kind: Literal["min", "max", "max_exclusive", "present", "propulsion_above", "declared_if", "info", "effective_date"]
    text: Text
    input: str | None = None
    inputs: list[str] = Field(default_factory=list)
    limit: float | None = None
    encouraged: float | None = None
    unit: str | None = None
    requires: str | None = None
    condition: str | None = None
    applies_when: str | None = None
    also_if_no_propulsion: str | None = None
    conditions_from: str | None = None
    conditions_from_confidence: Confidence | None = None
    note: Text | None = None


class FilingDef(_Model):
    schema_: Literal["gencube.filing/1"] = Field(alias="schema")
    id: str
    order: int
    title: Text
    authority: Text
    applies: Applies
    submission: Text
    provenance: Provenance
    contacts: list[Contact] = Field(default_factory=list)
    process_rules: list[Text] = Field(default_factory=list)
    open_points: list[Text] = Field(default_factory=list)
    variants: dict[str, Variant] = Field(default_factory=dict)
    repeat: str | None = None
    rules: list[Rule] = Field(default_factory=list)
    groups: list[GroupDef]

    def all_fields(self) -> list[tuple[GroupDef, FieldDef]]:
        return [(g, f) for g in self.groups for f in g.fields]

    def field_source(self, group: GroupDef, field: FieldDef) -> dict[str, Any]:
        """Source document, clause and confidence of one field, with the filing defaults filled in."""
        src = field.source or group.source or self.provenance.source
        clause = field.clause or (field.source.clause if field.source else None) or group.clause
        return {
            "document": src.title + (f", {src.rev}" if src.rev else ""),
            "clause": clause,
            "url": src.url or self.provenance.source.url,
            "confidence": field.confidence or self.provenance.confidence,
        }


def data_dir(root: str | Path | None = None) -> Path:
    return (Path(root) if root else find_repo_root()) / "data" / "regulatory"


def _check_schema(raw: Any, path: Path, expected: str) -> dict:
    if not isinstance(raw, dict) or raw.get("schema") != expected:
        raise DataError("error.wrong_schema", path=str(path), schema=str((raw or {}).get("schema")), expected=expected)
    return raw


@lru_cache(maxsize=None)
def _load_filings(folder: str) -> dict[str, FilingDef]:
    out: dict[str, FilingDef] = {}
    for path in sorted((Path(folder) / "filings").glob("*.yaml")):
        raw = _check_schema(read_yaml(path), path, FILING_SCHEMA)
        filing = FilingDef.model_validate(raw)
        out[filing.id] = filing
    return dict(sorted(out.items(), key=lambda kv: kv[1].order))


def load_filings(root: str | Path | None = None) -> dict[str, FilingDef]:
    """All filing definitions, in the order the filings are made."""
    return _load_filings(str(data_dir(root)))


@lru_cache(maxsize=None)
def _load_plain(folder: str, name: str, schema: str) -> dict:
    path = Path(folder) / name
    return _check_schema(read_yaml(path), path, schema)


def load_timelines(root: str | Path | None = None) -> dict:
    return _load_plain(str(data_dir(root)), "fees_and_timelines.yaml", TIMELINES_SCHEMA)


def load_pending(root: str | Path | None = None) -> dict:
    return _load_plain(str(data_dir(root)), "pending_law.yaml", PENDING_SCHEMA)


def load_routes(root: str | Path | None = None) -> dict:
    return _load_plain(str(data_dir(root)), "routes.yaml", ROUTES_SCHEMA)
