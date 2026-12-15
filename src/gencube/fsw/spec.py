"""The closed lists of ``data/protocols/``: framings, checksums, patterns, class interfaces, PUS mapping."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from gencube.core import find_repo_root, read_yaml
from gencube.core.errors import DataError
from gencube.core.values import LocalText, Provenance


class _M(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class ClassArg(_M):
    name: str
    type: str
    unit: str | None = None
    description: LocalText | None = None


class ClassOperation(_M):
    kind: str = Field("action", pattern="^(test|action|query|parameter|raw)$")
    required: bool = False
    args: list[ClassArg] = Field(default_factory=list)
    description: LocalText | None = None
    one_of: str | None = None
    provided_by: str | None = None
    hook: bool = False


class ClassTelemetry(_M):
    type: str
    unit: str | None = None
    required: bool = False
    description: LocalText | None = None
    one_of: str | None = None


class ClassShape(_M):
    name: LocalText
    operations: dict[str, ClassOperation] = Field(default_factory=dict)
    telemetry: dict[str, ClassTelemetry] = Field(default_factory=dict)


class ClassInterface(_M):
    schema_: str = Field("gencube.fsw.class_interface/1", alias="schema")
    id: str
    status: str = Field("adopted", pattern="^(adopted|proposal)$")
    unit_classes: list[str] = Field(default_factory=list)
    name: LocalText
    provenance: Provenance = Field(default_factory=Provenance)
    evidence: LocalText | None = None
    operations: dict[str, ClassOperation] = Field(default_factory=dict)
    telemetry: dict[str, ClassTelemetry] = Field(default_factory=dict)
    shapes: dict[str, ClassShape] = Field(default_factory=dict)


_INDEX = re.compile(r"\[\d+\]")


def normalise_field(name: str) -> str:
    """``element[0].stowed`` -> ``element[].stowed``: the key used in a class file."""
    return _INDEX.sub("[]", name)


@dataclass
class ResolvedClass:
    """Base set plus one class (and one shape) merged."""

    id: str
    shape: str | None
    status: str
    operations: dict[str, ClassOperation] = field(default_factory=dict)
    telemetry: dict[str, ClassTelemetry] = field(default_factory=dict)
    #: operation or telemetry name -> "base", class id or "class/shape"
    origin: dict[str, str] = field(default_factory=dict)


@dataclass
class Spec:
    root: Path
    framings: dict[str, dict]
    checksums: dict[str, dict]
    builtin_hooks: dict[str, dict]
    families: dict[str, dict]
    field_types: dict[str, Any]
    patterns: dict[str, dict]
    classes: dict[str, ClassInterface]
    pus: dict[str, Any]

    def class_for(self, unit_class: str) -> ClassInterface | None:
        for cls in self.classes.values():
            if unit_class in cls.unit_classes:
                return cls
        return None

    def resolve(self, unit_class: str, shape: str | None = None) -> ResolvedClass:
        base = self.classes["base"]
        cls = self.class_for(unit_class)
        out = ResolvedClass(id=cls.id if cls else "base", shape=shape, status=cls.status if cls else "adopted")
        for source, origin in ((base, "base"), (cls, cls.id if cls else None)):
            if source is None:
                continue
            for name, op in source.operations.items():
                out.operations[name] = op
                out.origin[name] = origin
            for name, tm in source.telemetry.items():
                out.telemetry[name] = tm
                out.origin[name] = origin
        if cls and shape and shape in cls.shapes:
            for name, op in cls.shapes[shape].operations.items():
                out.operations[name] = op
                out.origin[name] = f"{cls.id}/{shape}"
            for name, tm in cls.shapes[shape].telemetry.items():
                out.telemetry[name] = tm
                out.origin[name] = f"{cls.id}/{shape}"
        return out


def protocols_dir(root: str | Path | None = None) -> Path:
    return (Path(root) if root else find_repo_root()) / "data" / "protocols"


@lru_cache(maxsize=8)
def _load(root: str) -> Spec:
    base = Path(root)
    fr = read_yaml(base / "framings.yaml")
    pt = read_yaml(base / "patterns.yaml")
    for raw, name in ((fr, "gencube.fsw.framings/1"), (pt, "gencube.fsw.patterns/1")):
        if raw.get("schema") != name:
            raise DataError("error.wrong_schema", path=str(base), schema=raw.get("schema"), expected=name)
    classes = {}
    for path in sorted((base / "classes").glob("*.yaml")):
        cls = ClassInterface.model_validate(read_yaml(path))
        classes[cls.id] = cls
    pus_path = base / "pus_mapping.yaml"
    pus = read_yaml(pus_path) if pus_path.is_file() else {}
    return Spec(base, fr["framings"], fr["checksums"], fr.get("builtin_hooks", {}), fr["families"], fr["field_types"],
                pt["patterns"], classes, pus)


def load_spec(root: str | Path | None = None) -> Spec:
    """Load the closed lists from ``<root>/data/protocols`` (the repository by default)."""
    return _load(str(protocols_dir(root)))
