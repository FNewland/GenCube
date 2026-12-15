"""The two stores and the loader that overlays them.

Public tier: ``catalogue/`` and ``data/`` in the repository.
Private tier: a directory outside the repository (``GENCUBE_PRIVATE``, default
``~/.gencube/private``). The loader lays private records over public ones field by
field, marks each value with the tier it came from, and refuses to write private
values under the repository.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .adapter import ADAPTER_SCHEMA, AdapterBuild
from .errors import DataError, RefError, TierError
from .io import deep_merge, dump_model, read_yaml, validate, write_yaml
from .mission import CONTRACT_SCHEMA, PayloadContract
from .part import PART_SCHEMA, PartRecord
from .profile import PORT_CLASSES_SCHEMA, PROFILE_SCHEMA, BackboneProfile, PortClassTable
from .protocol import PROTOCOL_SCHEMA, UnitProtocol
from .values import Provenance, Range, Value
from .vocab import Tier

#: kind -> (directory under catalogue/ or data/, schema, tiered?)
KINDS: dict[str, tuple[str, str, bool]] = {
    "part": ("catalogue/parts", PART_SCHEMA, True),
    "protocol": ("catalogue/protocols", PROTOCOL_SCHEMA, True),
    "adapter": ("catalogue/adapters", ADAPTER_SCHEMA, True),
    "profile": ("data/profiles", PROFILE_SCHEMA, False),
    "contract": ("data/payload_contracts", CONTRACT_SCHEMA, False),
}
_PRIVATE_DIRS = {"part": "parts", "protocol": "protocols", "adapter": "adapters"}


def find_repo_root(start: str | Path | None = None) -> Path:
    """Locate the GenCube data root: ``GENCUBE_ROOT``, then a parent of ``start`` or of this file holding catalogue/ and data/."""
    env = os.environ.get("GENCUBE_ROOT")
    if env:
        return Path(env).resolve()
    candidates = [Path(start).resolve()] if start else [Path.cwd()]
    candidates.append(Path(__file__).resolve())
    for origin in candidates:
        for folder in [origin, *origin.parents]:
            if (folder / "catalogue").is_dir() and (folder / "data").is_dir():
                return folder
    raise DataError("error.no_root")


def private_root_default() -> Path:
    env = os.environ.get("GENCUBE_PRIVATE")
    return Path(env).expanduser() if env else Path.home() / ".gencube" / "private"


def is_inside(path: Path, folder: Path) -> bool:
    path, folder = Path(path).resolve(), Path(folder).resolve()
    return path == folder or folder in path.parents


def file_stem(record_id: str) -> str:
    return record_id.lower()


class PrivateStore:
    """The private store. Every write goes through :meth:`_guard`, which refuses a path under the repository."""

    def __init__(self, root: str | Path, repo_root: str | Path):
        self.root = Path(root).expanduser()
        self.repo_root = Path(repo_root)
        self._guard(self.root)

    def _guard(self, path: Path) -> Path:
        if is_inside(path, self.repo_root):
            raise TierError("error.private_in_repo", path=str(path), repo=str(self.repo_root))
        if not is_inside(path, self.root):
            raise TierError("error.private_escape", path=str(path), root=str(self.root))
        return path

    def path(self, kind: str, record_id: str) -> Path:
        return self.root / _PRIVATE_DIRS[kind] / f"{file_stem(record_id)}.yaml"

    def ids(self, kind: str) -> list[str]:
        folder = self.root / _PRIVATE_DIRS[kind]
        return sorted(p.stem for p in folder.glob("*.yaml")) if folder.is_dir() else []

    def read(self, kind: str, record_id: str) -> dict[str, Any] | None:
        path = self.path(kind, record_id)
        return read_yaml(path) if path.is_file() else None

    def write(self, kind: str, record_id: str, raw: dict[str, Any], header: str | None = None) -> Path:
        path = self._guard(self.path(kind, record_id))
        write_yaml(path, raw, header)
        return path

    # -- attached documents -------------------------------------------------
    @property
    def _index_path(self) -> Path:
        return self.root / "documents" / "index.yaml"

    def documents(self, part_id: str | None = None) -> list[dict[str, Any]]:
        index = read_yaml(self._index_path) if self._index_path.is_file() else {}
        entries = index.get("documents", []) if index else []
        return [e for e in entries if part_id is None or e["part"] == part_id]

    def attach(self, part_id: str, document: str | Path, title: str | None = None) -> dict[str, Any]:
        """Copy a document into the private store and record its hash. The document is not parsed."""
        src = Path(document)
        if not src.is_file():
            raise DataError("error.file_not_found", path=str(src))
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        dest = self._guard(self.root / "documents" / file_stem(part_id) / src.name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        entry = {
            "part": part_id,
            "file": str(dest.relative_to(self.root)),
            "title": title or src.name,
            "sha256": digest,
            "bytes": src.stat().st_size,
            "attached": _dt.date.today().isoformat(),
        }
        entries = [e for e in self.documents() if not (e["part"] == part_id and e["file"] == entry["file"])]
        entries.append(entry)
        write_yaml(self._guard(self._index_path), {"schema": "gencube.documents/1", "documents": entries})
        return entry


@dataclass
class Loaded:
    """A validated record with the bookkeeping of where its values came from."""

    kind: str
    id: str
    model: BaseModel
    has_public: bool
    has_private: bool
    private_paths: frozenset[str] = field(default_factory=frozenset)

    def is_private(self, path: str) -> bool:
        """True when the value at the dotted ``path`` (or anything under it) came from the private store."""
        if self.has_private and not self.has_public:
            return True
        return any(p == path or p.startswith(path + ".") or path.startswith(p + ".") for p in self.private_paths)


class Catalogue:
    """Read access to both tiers, with overlay and reference resolution."""

    def __init__(self, root: str | Path | None = None, private: str | Path | None = None, use_private: bool = True):
        self.root = Path(root).resolve() if root else find_repo_root()
        self.private: PrivateStore | None = None
        if use_private:
            self.private = PrivateStore(private if private else private_root_default(), self.root)
        self._cache: dict[tuple[str, str], Loaded] = {}
        self._loading: list[tuple[str, str]] = []

    # -- listing ------------------------------------------------------------
    def _public_dir(self, kind: str) -> Path:
        return self.root / KINDS[kind][0]

    def public_path(self, kind: str, record_id: str) -> Path:
        return self._public_dir(kind) / f"{file_stem(record_id)}.yaml"

    def public_ids(self, kind: str) -> list[str]:
        folder = self._public_dir(kind)
        return sorted(p.stem for p in folder.glob("*.yaml")) if folder.is_dir() else []

    def ids(self, kind: str) -> list[str]:
        ids = set(self.public_ids(kind))
        if self.private and KINDS[kind][2]:
            ids.update(self.private.ids(kind))
        return sorted(ids)

    # -- loading ------------------------------------------------------------
    def load(self, kind: str, record_id: str) -> Loaded:
        if kind not in KINDS:
            raise DataError("error.unknown_kind", kind=kind, known=", ".join(KINDS))
        key = (kind, file_stem(record_id))
        if key in self._cache:
            return self._cache[key]
        if key in self._loading:
            chain = " -> ".join(f"{k}:{i}" for k, i in [*self._loading, key])
            raise RefError("error.ref_cycle", chain=chain)
        self._loading.append(key)
        try:
            loaded = self._load(kind, key[1])
        finally:
            self._loading.pop()
        self._cache[key] = loaded
        return loaded

    def _load(self, kind: str, stem: str) -> Loaded:
        _, schema, tiered = KINDS[kind]
        pub_path = self.public_path(kind, stem)
        public = read_yaml(pub_path) if pub_path.is_file() else None
        private = self.private.read(kind, stem) if (self.private and tiered) else None
        if public is None and private is None:
            raise DataError("error.unknown_record", kind=kind, id=stem)
        if public is not None:
            _refuse_private_marks(public, str(pub_path))
        touched: set[str] = set()
        if public is not None and private is not None:
            raw = deep_merge(public, {k: v for k, v in private.items() if k != "schema"}, "", touched)
        else:
            raw = public if public is not None else private
        where = str(pub_path if public is not None else self.private.path(kind, stem))
        raw = self._resolve_refs(raw, "", touched)
        model = validate(raw, where, schema)
        loaded = Loaded(kind, getattr(model, "id", stem), model, public is not None, private is not None, frozenset(touched))
        _stamp_tiers(model, "", loaded)
        return loaded

    def part(self, part_id: str) -> PartRecord:
        return self.load("part", part_id).model  # type: ignore[return-value]

    def protocol(self, protocol_id: str) -> UnitProtocol:
        return self.load("protocol", protocol_id).model  # type: ignore[return-value]

    def adapter(self, adapter_id: str) -> AdapterBuild:
        return self.load("adapter", adapter_id).model  # type: ignore[return-value]

    def profile(self, profile_id: str) -> BackboneProfile:
        return self.load("profile", profile_id).model  # type: ignore[return-value]

    def contract(self, contract_id: str) -> PayloadContract:
        return self.load("contract", contract_id).model  # type: ignore[return-value]

    def port_classes(self) -> PortClassTable:
        path = self.root / "data" / "port_classes.yaml"
        return validate(read_yaml(path), str(path), PORT_CLASSES_SCHEMA)  # type: ignore[return-value]

    def load_file(self, path: str | Path, expect: str | None = None) -> BaseModel:
        """Read a stand-alone file (mission, stack list), resolve its references and validate it."""
        return validate(self._resolve_refs(read_yaml(path), "", set()), str(path), expect)

    def has(self, kind: str, record_id: str) -> bool:
        return file_stem(record_id) in self.ids(kind)

    # -- references ---------------------------------------------------------
    def _resolve_refs(self, node: Any, path: str, touched: set[str]) -> Any:
        if isinstance(node, dict):
            if isinstance(node.get("ref"), str) and not ({"value", "min", "max"} & node.keys()):
                resolved, private = self.resolve_ref(node["ref"])
                resolved.update({k: v for k, v in node.items() if k != "ref"})
                if private:
                    touched.add(path)
                return resolved
            return {k: self._resolve_refs(v, f"{path}.{k}" if path else str(k), touched) for k, v in node.items()}
        if isinstance(node, list):
            return [self._resolve_refs(v, f"{path}.{i}" if path else str(i), touched) for i, v in enumerate(node)]
        return node

    def resolve_ref(self, ref: str) -> tuple[dict[str, Any], bool]:
        """Resolve ``kind:id#dotted.path`` to value data that keeps the target's provenance.

        Returns the data and whether the target value is private.
        """
        try:
            head, dotted = ref.split("#", 1)
            kind, record_id = head.split(":", 1)
        except ValueError as exc:
            raise RefError("error.ref_syntax", ref=ref) from exc
        if kind not in KINDS:
            raise RefError("error.ref_syntax", ref=ref)
        try:
            target = self.load(kind, record_id)
        except DataError as exc:
            if exc.key == "error.unknown_record":
                raise RefError("error.ref_target", ref=ref) from exc
            raise
        node: Any = target.model
        for step in dotted.split("."):
            try:
                if isinstance(node, BaseModel):
                    node = getattr(node, "schema_" if step == "schema" else step)
                elif isinstance(node, dict):
                    node = node[step] if step in node else node[_enum_key(node, step)]
                elif isinstance(node, list):
                    node = node[int(step)]
                else:
                    raise KeyError(step)
            except (AttributeError, KeyError, IndexError, ValueError) as exc:
                raise RefError("error.ref_path", ref=ref, step=step) from exc
        default = getattr(target.model, "provenance", None)
        if isinstance(node, (Value, Range)):
            prov = node.merged_with(default)
            data = node.model_dump(exclude_none=True, mode="json", exclude={"source", "confidence", "tier", "ref"})
        elif isinstance(node, (bool, int, float, str, list)):
            prov = Provenance().merged_with(default)
            data = {"value": node}
        else:
            raise RefError("error.ref_not_value", ref=ref)
        private = target.is_private(dotted) or prov.tier == Tier.private
        data["confidence"] = str(prov.confidence)
        if prov.source is not None:
            data["source"] = prov.source.model_dump(exclude_none=True, mode="json")
        data["ref"] = ref
        return data, private

    # -- writing ------------------------------------------------------------
    def write_public(self, kind: str, model: BaseModel, header: str | None = None) -> Path:
        """Write a record into the repository. Refused when it holds any private value."""
        assert_public(model)
        for loaded in self._cache.values():
            if loaded.model is model and loaded.has_private:
                raise TierError("error.private_in_public_write", fields="(private overlay)", count=len(loaded.private_paths))
        path = self.public_path(kind, getattr(model, "id"))
        write_yaml(path, dump_model(model), header)
        self._cache.pop((kind, file_stem(getattr(model, "id"))), None)
        return path

    def write_private_overlay(self, kind: str, record_id: str, overlay: dict[str, Any], header: str | None = None, replace: bool = False) -> Path:
        """Validate an overlay against the public record and store it in the private store.

        The overlay merges onto what the private store already holds for the record, unless ``replace`` is set.
        """
        if self.private is None:
            raise TierError("error.no_private_store")
        stem = file_stem(record_id)
        pub_path = self.public_path(kind, stem)
        public = read_yaml(pub_path) if pub_path.is_file() else None
        existing = {} if replace else (self.private.read(kind, stem) or {})
        merged_overlay = deep_merge(existing, overlay)
        merged_overlay["schema"] = KINDS[kind][1]
        merged_overlay["id"] = (public or merged_overlay).get("id", record_id)
        candidate = deep_merge(public, merged_overlay) if public is not None else merged_overlay
        validate(self._resolve_refs(candidate, "", set()), f"{kind}:{record_id}", KINDS[kind][1])
        path = self.private.write(kind, stem, merged_overlay, header)
        self._cache.pop((kind, stem), None)
        return path


def _enum_key(mapping: dict, step: str):
    for key in mapping:
        if str(key) == step:
            return key
    raise KeyError(step)


def _refuse_private_marks(node: Any, where: str, path: str = "") -> None:
    """A file in the repository must not declare any value private."""
    if isinstance(node, dict):
        if node.get("tier") == "private":
            raise TierError("error.private_mark_in_public", path=where, field=path or "(record)")
        for key, value in node.items():
            _refuse_private_marks(value, where, f"{path}.{key}" if path else str(key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            _refuse_private_marks(value, where, f"{path}.{i}" if path else str(i))


def _stamp_tiers(node: Any, path: str, loaded: Loaded) -> None:
    """Give every value in a loaded record an explicit tier."""
    if isinstance(node, Provenance):
        private = (not loaded.has_public) or loaded.is_private(path) or node.tier == Tier.private
        object.__setattr__(node, "tier", Tier.private if private else Tier.public)
    if isinstance(node, BaseModel):
        for name in type(node).model_fields:
            key = "schema" if name == "schema_" else ("from" if name == "from_" else name)
            _stamp_tiers(getattr(node, name), f"{path}.{key}" if path else key, loaded)
    elif isinstance(node, dict):
        for key, value in node.items():
            _stamp_tiers(value, f"{path}.{key}" if path else str(key), loaded)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            _stamp_tiers(value, f"{path}.{i}" if path else str(i), loaded)


def private_values(node: Any, path: str = "") -> list[str]:
    """Dotted paths of every value in a model that is marked private (references excluded: they store no value)."""
    found: list[str] = []
    if isinstance(node, Provenance) and node.tier == Tier.private and not getattr(node, "ref", None):
        found.append(path or "(record)")
    if isinstance(node, BaseModel):
        for name in type(node).model_fields:
            found += private_values(getattr(node, name), f"{path}.{name}" if path else name)
    elif isinstance(node, dict):
        for key, value in node.items():
            found += private_values(value, f"{path}.{key}" if path else str(key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            found += private_values(value, f"{path}.{i}" if path else str(i))
    return found


def assert_public(model: BaseModel) -> None:
    """Raise :class:`TierError` when the model holds a private value."""
    found = private_values(model)
    if found:
        raise TierError("error.private_in_public_write", fields=", ".join(found[:8]), count=len(found))
