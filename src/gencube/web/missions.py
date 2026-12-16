"""The missions the interface can open: the examples of the repository and the files a user opens, uploads or creates.

A mission is a mission file with up to three companion files beside it: the engineering file, the regulatory inputs
and the flight software bindings. Files a user uploads or creates are kept in the work folder, outside the repository.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

from ..core import GencubeError, MissionProject
from ..core.io import write_yaml

GROUPS = ("worked", "reference", "example", "user")
SIDE_FILES = ("engineering", "regulatory_inputs", "bindings")
_SCHEMAS = {"engineering": "gencube.engineering/1", "regulatory_inputs": "gencube.regulatory_inputs/1", "bindings": "gencube.fsw.bindings/1"}


@dataclass
class MissionEntry:
    key: str
    path: Path
    group: str
    name: str = ""
    size: str = ""
    profile: str = ""
    engineering: Path | None = None
    regulatory_inputs: Path | None = None
    bindings: Path | None = None

    def stamp(self) -> tuple:
        """Changes when the mission file or one of its companion files changes."""
        out = []
        for path in (self.path, self.engineering, self.regulatory_inputs, self.bindings):
            out.append((str(path), path.stat().st_mtime_ns) if path and path.is_file() else None)
        return tuple(out)


def _head(path: Path) -> dict | None:
    """Id, name, size and profile of a mission file, or None when the file is not a mission."""
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError, UnicodeDecodeError):
        return None
    if not isinstance(raw, dict) or raw.get("schema") != "gencube.mission/1" or not raw.get("id"):
        return None
    return {"id": str(raw["id"]), "name": str((raw.get("identity") or {}).get("name") or raw["id"]), "size": str(raw.get("size") or ""), "profile": str(raw.get("profile") or "")}


def _schema_of(path: Path) -> str | None:
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"schema:\s*['\"]?([\w./-]+)", line)
                if m:
                    return m.group(1)
    except (OSError, UnicodeDecodeError):
        return None
    return None


def companions(path: Path) -> dict[str, Path | None]:
    """The companion files found beside a mission file, by the naming used in the examples."""
    folder, stem = path.parent, path.stem
    short = stem[len("mission_"):] if stem.startswith("mission_") else stem
    candidates = {
        "engineering": [folder / "engineering.yaml", folder / f"{stem}.engineering.yaml", folder / "engineering" / f"{stem}.engineering.yaml"],
        "regulatory_inputs": [folder / "regulatory_inputs.yaml", folder / f"{stem}.regulatory_inputs.yaml", folder / f"inputs_{short}.yaml"],
        "bindings": [folder / "fsw_bindings.yaml", folder / f"{stem}.fsw_bindings.yaml", folder / f"bindings_{short}.yaml"],
    }
    found: dict[str, Path | None] = {}
    for kind, paths in candidates.items():
        found[kind] = next((p for p in paths if p.is_file() and _schema_of(p) == _SCHEMAS[kind]), None)
    return found


class Registry:
    """Missions by key. The examples are found in the repository; user missions are remembered in the work folder."""

    def __init__(self, root: Path, workdir: Path):
        self.root, self.workdir = Path(root), Path(workdir)
        self.entries: dict[str, MissionEntry] = {}
        ex = self.root / "examples"
        for group, pattern in (("worked", "worked/*/mission.yaml"), ("reference", "configurator/ref-*.yaml"), ("example", "mission_*.yaml"),
                               ("example", "engineering/*/mission.yaml"), ("example", "regulatory/mission_*.yaml"), ("example", "fsw/mission_*.yaml"),
                               ("example", "mech/mission_*.yaml")):
            for path in sorted(ex.glob(pattern)):
                self._add(path, group)
        for line in self._remembered():
            path = Path(line)
            if path.is_file():
                self._add(path, "user")

    @property
    def _list_file(self) -> Path:
        return self.workdir / "missions.txt"

    def _remembered(self) -> list[str]:
        try:
            return [ln.strip() for ln in self._list_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
        except OSError:
            return []

    def _add(self, path: Path, group: str) -> MissionEntry | None:
        path = path.resolve()
        for entry in self.entries.values():
            if entry.path == path:
                return entry
        head = _head(path)
        if head is None:
            return None
        key, n = head["id"], 2
        while key in self.entries:
            key, n = f"{head['id']}-{n}", n + 1
        entry = MissionEntry(key, path, group, head["name"], head["size"], head["profile"], **companions(path))
        self.entries[key] = entry
        return entry

    def get(self, key: str) -> MissionEntry | None:
        return self.entries.get(key)

    def by_group(self) -> dict[str, list[MissionEntry]]:
        return {g: [e for e in self.entries.values() if e.group == g] for g in GROUPS}

    def open(self, path: str | Path) -> MissionEntry:
        """Register a mission file by its path. Raises GencubeError when it is not a mission file."""
        p = Path(path).expanduser()
        if not p.is_file():
            raise GencubeError("error.file_not_found", path=str(path))
        entry = self._add(p, "user")
        if entry is None:
            raise GencubeError("error.wrong_schema", path=str(path), schema=str(_schema_of(p)), expected="gencube.mission/1")
        if entry.group == "user":
            lines = self._remembered()
            if str(entry.path) not in lines:
                self.workdir.mkdir(parents=True, exist_ok=True)
                self._list_file.write_text("\n".join(lines + [str(entry.path)]) + "\n", encoding="utf-8")
        return entry

    def store(self, raw: dict, catalogue) -> MissionEntry:
        """Validate a mission and write it in the work folder (``missions/<id>/mission.yaml``), then register it."""
        model = MissionProject.model_validate(raw)
        folder = self.workdir / "missions" / model.id
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "mission.yaml"
        write_yaml(path, raw, header="Mission file written by the GenCube web interface. Check every value marked assumed.")
        catalogue.load_file(path, "gencube.mission/1")   # the same reading and checks as the command line
        return self.open(path)

    def set_companion(self, entry: MissionEntry, kind: str, path: str | None) -> None:
        if kind not in SIDE_FILES:
            raise KeyError(kind)
        if not path:
            setattr(entry, kind, None)
            return
        p = Path(path).expanduser()
        if not p.is_absolute() and (self.root / p).is_file():   # a path shown relative to the repository is read from there
            p = self.root / p
        if not p.is_file():
            raise GencubeError("error.file_not_found", path=str(path))
        if _schema_of(p) != _SCHEMAS[kind]:
            raise GencubeError("error.wrong_schema", path=str(path), schema=str(_schema_of(p)), expected=_SCHEMAS[kind])
        setattr(entry, kind, p.resolve())


def mission_from_form(form: dict, today: date | None = None) -> dict:
    """A mission file as a dictionary, from the fields of the creation form. Values the form sets are marked assumed."""
    def val(text, unit):
        text = (text or "").strip().replace(",", ".")
        return {"value": float(text), "unit": unit, "confidence": "assumed", "note": "Entered in the web form; not yet justified."} if text else None

    mission_id = re.sub(r"[^a-z0-9]+", "-", (form.get("id") or "").lower()).strip("-")
    size = form.get("size") or "3U"
    raw: dict = {
        "schema": "gencube.mission/1", "id": mission_id,
        "identity": {"name": (form.get("name") or mission_id).strip(), "version": "0.1", "date": (today or date.today()).isoformat()},
        "language": form.get("language") or "en", "size": size, "profile": form.get("profile") or ("GC-B" if size in ("6U", "12U") else "GC-A"),
        "orbit": {"type": form.get("orbit_type") or "undecided"}, "parts": [],
    }
    if size == "4U":
        raw["custom_size"] = True
    for key, unit, field in (("altitude_km", "km", "altitude_km"), ("lifetime_years", "a", "lifetime_years"), ("inclination_deg", "deg", "inclination_deg")):
        value = val(form.get(field), unit)
        if value:
            raw["orbit"][key] = value
    if (form.get("ltan") or "").strip():
        raw["orbit"]["ltan"] = form["ltan"].strip()
    n = 0
    positions: dict[str, int] = {}
    while f"part_{n}" in form or f"designator_{n}" in form:
        part, designator = (form.get(f"part_{n}") or "").strip(), (form.get(f"designator_{n}") or "").strip().lower()
        stack = (form.get(f"stack_{n}") or "").strip()
        n += 1
        if not part:
            continue
        row = {"designator": designator or f"unit{n}", "part": part}
        if stack:
            positions[stack] = positions.get(stack, 0) + 1
            row.update(stack=stack, position=positions[stack])
        raw["parts"].append(row)
    return raw
