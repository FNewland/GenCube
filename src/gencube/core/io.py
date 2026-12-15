"""YAML reading and writing, schema dispatch, merging."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

from .adapter import ADAPTER_SCHEMA, AdapterBuild
from .errors import DataError
from .mission import CONTRACT_SCHEMA, MISSION_SCHEMA, STACK_SCHEMA, MissionProject, PayloadContract, StackList
from .part import PART_SCHEMA, PartRecord
from .profile import PORT_CLASSES_SCHEMA, PROFILE_SCHEMA, BackboneProfile, PortClassTable
from .protocol import PROTOCOL_SCHEMA, UnitProtocol

#: schema key -> model. The ``schema:`` key of a file selects its model.
MODELS: dict[str, type[BaseModel]] = {
    PART_SCHEMA: PartRecord,
    PROFILE_SCHEMA: BackboneProfile,
    PORT_CLASSES_SCHEMA: PortClassTable,
    ADAPTER_SCHEMA: AdapterBuild,
    PROTOCOL_SCHEMA: UnitProtocol,
    MISSION_SCHEMA: MissionProject,
    CONTRACT_SCHEMA: PayloadContract,
    STACK_SCHEMA: StackList,
}


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that refuses a mapping with the same key twice."""


def _construct_mapping(loader, node, deep=False):
    seen = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise yaml.constructor.ConstructorError(None, None, f"duplicate key {key!r}", key_node.start_mark)
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


_UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def read_yaml(path: str | Path) -> Any:
    path = Path(path)
    try:
        with open(path, encoding="utf-8") as fh:
            return yaml.load(fh, Loader=_UniqueKeyLoader)
    except FileNotFoundError as exc:
        raise DataError("error.file_not_found", path=str(path)) from exc
    except yaml.YAMLError as exc:
        raise DataError("error.yaml", path=str(path), detail=str(exc).replace("\n", " ")) from exc


class _Dumper(yaml.SafeDumper):
    pass


def _str_representer(dumper, data):
    style = "|" if "\n" in data else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", data, style=style)


_Dumper.add_representer(str, _str_representer)


def to_yaml(data: Any) -> str:
    return yaml.dump(data, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=120, default_flow_style=None)


def write_yaml(path: str | Path, data: Any, header: str | None = None) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = to_yaml(data)
    if header:
        text = "".join(f"# {line}\n" if line else "#\n" for line in header.splitlines()) + text
    path.write_text(text, encoding="utf-8")


def validation_detail(exc: ValidationError) -> str:
    parts = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err["loc"])
        parts.append(f"{loc}: {err['msg']}")
    return "; ".join(parts)


def validate(raw: Any, where: str = "<data>", expect: str | None = None) -> BaseModel:
    """Validate raw data against the model its ``schema:`` key names."""
    if not isinstance(raw, dict) or "schema" not in raw:
        raise DataError("error.no_schema_key", path=where)
    schema = raw["schema"]
    if schema not in MODELS:
        raise DataError("error.unknown_schema", path=where, schema=str(schema), known=", ".join(sorted(MODELS)))
    if expect and schema != expect:
        raise DataError("error.wrong_schema", path=where, schema=str(schema), expected=expect)
    try:
        return MODELS[schema].model_validate(raw)
    except ValidationError as exc:
        raise DataError("error.validation", path=where, detail=validation_detail(exc)) from exc


def load_file(path: str | Path, expect: str | None = None) -> BaseModel:
    """Read and validate one stand-alone file (no overlay, no reference resolution)."""
    return validate(read_yaml(path), str(path), expect)


def _collapse_refs(node: Any) -> Any:
    if isinstance(node, dict):
        if isinstance(node.get("ref"), str) and "#" in node["ref"]:
            return {"ref": node["ref"]}
        return {k: _collapse_refs(v) for k, v in node.items()}
    if isinstance(node, list):
        return [_collapse_refs(v) for v in node]
    return node


def dump_model(model: BaseModel, *, keep_tier: bool = False) -> dict[str, Any]:
    """Turn a model back into file data: schema key first, defaults left out, references kept as references."""
    data = model.model_dump(by_alias=True, exclude_none=True, exclude_defaults=True, mode="json")
    data = _collapse_refs(data)
    if not keep_tier:
        data = _strip_key(data, "tier")
    schema = getattr(model, "schema_", None)
    if schema is not None:
        data = {"schema": schema, **{k: v for k, v in data.items() if k != "schema"}}
    return data


def _strip_key(node: Any, key: str) -> Any:
    if isinstance(node, dict):
        return {k: _strip_key(v, key) for k, v in node.items() if k != key}
    if isinstance(node, list):
        return [_strip_key(v, key) for v in node]
    return node


def deep_merge(base: Any, over: Any, path: str = "", touched: set[str] | None = None) -> Any:
    """Merge ``over`` onto ``base`` field by field.

    Mappings merge key by key; anything else replaces. A null in ``over`` removes
    the key. ``touched`` collects the dotted path of every value ``over`` set.
    """
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for key, value in over.items():
            sub = f"{path}.{key}" if path else str(key)
            if value is None:
                out.pop(key, None)
                if touched is not None:
                    touched.add(sub)
            else:
                out[key] = deep_merge(base.get(key), value, sub, touched)
        return out
    if touched is not None:
        _collect_leaves(over, path, touched)
    return over


def _collect_leaves(node: Any, path: str, touched: set[str]) -> None:
    if isinstance(node, dict) and node:
        for key, value in node.items():
            _collect_leaves(value, f"{path}.{key}" if path else str(key), touched)
    else:
        touched.add(path)


def validate_model(model: type[BaseModel], raw: Any, where: str = "<data>") -> BaseModel:
    """Validate raw data against a model that is not in :data:`MODELS` (a table of another package)."""
    try:
        return model.model_validate(raw)
    except ValidationError as exc:
        raise DataError("error.validation", path=where, detail=validation_detail(exc)) from exc
