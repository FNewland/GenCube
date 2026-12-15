"""Where UnitProtocol records live, by tier.

Public tier: ``data/protocols/units/`` (open and synthetic units kept by this package) and
``catalogue/protocols/`` (the core catalogue). Private tier: ``protocols/`` of the private store.
A record taken from vendor documents or from vendor-copyright code is written to the private store only.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from gencube.core import UnitProtocol, find_repo_root, read_yaml
from gencube.core.errors import DataError, GencubeError, TierError
from gencube.core.io import validate
from gencube.core.protocol import PROTOCOL_SCHEMA
from gencube.core.store import PrivateStore, is_inside, private_root_default


class FswError(GencubeError):
    """An error of this package; its key is looked up in the package catalogue, then in the core one."""

    def __init__(self, key: str, **params):
        self.key = key
        self.params = params
        Exception.__init__(self, self.message("en"))

    def message(self, lang: str = "en") -> str:
        from .i18n import t

        return t(self.key, lang, **self.params)


def plain(model: Any) -> dict:
    """A record as plain data, without empty values."""
    return model.model_dump(mode="json", by_alias=True, exclude_none=True, exclude_defaults=False)


class ProtocolStore:
    def __init__(self, root: str | Path | None = None, private: str | Path | None = None, use_private: bool = True):
        self.root = Path(root).resolve() if root else find_repo_root()
        self.units_dir = self.root / "data" / "protocols" / "units"
        self.catalogue_dir = self.root / "catalogue" / "protocols"
        self.private: PrivateStore | None = PrivateStore(private if private else private_root_default(), self.root) if use_private else None
        self._cache: dict[str, tuple[UnitProtocol, str, Path]] = {}

    def public_ids(self) -> list[str]:
        ids = set()
        for folder in (self.units_dir, self.catalogue_dir):
            if folder.is_dir():
                ids.update(p.stem for p in folder.glob("*.yaml"))
        return sorted(ids)

    def private_ids(self) -> list[str]:
        return self.private.ids("protocol") if self.private else []

    def ids(self) -> list[str]:
        return sorted(set(self.public_ids()) | set(self.private_ids()))

    def _find(self, record_id: str) -> tuple[dict, str, Path]:
        stem = record_id.lower()
        for folder in (self.units_dir, self.catalogue_dir):
            path = folder / f"{stem}.yaml"
            if path.is_file():
                return read_yaml(path), "public", path
        if self.private:
            raw = self.private.read("protocol", stem)
            if raw is not None:
                return raw, "private", self.private.path("protocol", stem)
        raise DataError("error.unknown_record", kind="protocol", id=record_id)

    def load(self, record_id: str) -> UnitProtocol:
        if record_id not in self._cache:
            raw, tier, path = self._find(record_id)
            self._cache[record_id] = (validate(raw, str(path), PROTOCOL_SCHEMA), tier, path)  # type: ignore[assignment]
        return self._cache[record_id][0]

    def tier(self, record_id: str) -> str:
        self.load(record_id)
        return self._cache[record_id][1]

    def path(self, record_id: str) -> Path:
        self.load(record_id)
        return self._cache[record_id][2]

    def has(self, record_id: str) -> bool:
        return record_id.lower() in self.ids()

    def write_private(self, raw: dict, header: str | None = None) -> Path:
        """Validate a record and write it to the private store."""
        if self.private is None:
            raise TierError("error.no_private_store")
        validate(raw, f"protocol:{raw.get('id')}", PROTOCOL_SCHEMA)
        self._cache.pop(str(raw["id"]), None)
        return self.private.write("protocol", str(raw["id"]).lower(), raw, header)

    def guard_output(self, out_dir: str | Path, record_ids: list[str]) -> list[str]:
        """Ids of private records that would be written under the repository at ``out_dir``. Empty when the output is safe."""
        if not is_inside(Path(out_dir), self.root):
            return []
        return [r for r in record_ids if self.tier(r) == "private"]


def load_protocol_file(path: str | Path) -> UnitProtocol:
    return validate(read_yaml(path), str(path), PROTOCOL_SCHEMA)  # type: ignore[return-value]
