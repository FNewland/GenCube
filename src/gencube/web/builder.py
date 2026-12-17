"""Building a mission in the browser: edit the mission file and try catalogue parts against the design as it stands.

Nothing here decides whether a part fits. Each candidate is put into a copy of the mission in memory and the copy is
run through ``gencube.configurator.configure``, the same function the command line and the other pages use. The status
of a candidate is the difference between the findings of that trial and the findings of the mission as it is now.

A part with a conflict can still be selected: the conflict then shows on the findings page until something else changes.
Only missions kept in the work folder are edited. An example of the repository, or a file opened from elsewhere, is
copied into the work folder first, because writing a mission file from here drops its comments.
"""

from __future__ import annotations

import copy
import os
import shutil
import tempfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from ..core import GencubeError, MissionProject
from ..core.io import write_yaml
from ..core.store import is_inside
from . import status as S
from .missions import MissionEntry, Registry

HEADER = "Mission file written by the GenCube web interface. Check every value marked assumed."
WEB_NOTE = "Entered in the web form; not yet justified."
SIZES = ("1U", "2U", "3U", "4U", "6U", "12U")
ORBITS = ("sso", "leo_inclined", "iss", "other", "undecided")
RAILS = ("P5V", "P3V3", "VBAT")
PORT_CLASSES = tuple(f"P{i}" for i in range(1, 11))
THERMAL = ("T0", "T1", "T2", "T3", "T4", "unknown")

#: The functions of a bus, in the order a design is usually built, with the catalogue categories each one draws on.
FUNCTIONS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("power", ("eps", "battery", "solar_panel")),
    ("computer", ("obc", "carrier_board")),
    ("radio", ("uhf_radio", "sband_tx", "xband_tx")),
    ("antenna", ("antenna", "antenna_release")),
    ("attitude", ("adcs_integrated", "reaction_wheel", "magnetorquer", "sun_sensor", "star_tracker", "magnetometer")),
    ("navigation", ("gnss",)),
    ("propulsion", ("propulsion",)),
    ("payload", ("camera", "payload_processor")),
    ("structure", ("structure", "mechanical_adapter", "deployable")),
    ("other", ("custom", "harness_adapter", "adapter_board")),
)
FUNCTION_OF = {cat: name for name, cats in FUNCTIONS for cat in cats}
SHORT = {"eps": "eps", "battery": "bat", "solar_panel": "sp", "obc": "obc", "carrier_board": "carrier", "uhf_radio": "radio", "sband_tx": "sband",
         "xband_tx": "xband", "antenna": "antenna", "antenna_release": "release", "adcs_integrated": "adcs", "reaction_wheel": "rw", "magnetorquer": "mtq",
         "sun_sensor": "sun", "star_tracker": "str", "magnetometer": "mag", "gnss": "gnss", "propulsion": "prop", "camera": "cam",
         "payload_processor": "pproc", "structure": "structure", "mechanical_adapter": "mech", "deployable": "deploy"}
#: Categories whose parts are stack boards unless their record says otherwise.
BOARDS = {"eps", "obc", "carrier_board", "uhf_radio", "sband_tx", "xband_tx", "adcs_integrated", "magnetorquer", "gnss", "payload_processor"}
#: Best first, for the order of a candidate list.
RANK = {S.MEETS: 0, S.MARGINAL: 1, S.UNKNOWN: 2, S.UNCHECKABLE: 3, S.FAILS: 4}


def editable(entry: MissionEntry, workdir: Path) -> bool:
    return is_inside(entry.path, Path(workdir) / "missions")


def read_raw(path: Path) -> dict:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise GencubeError("error.wrong_schema", path=str(path), schema="-", expected="gencube.mission/1")
    return raw


def save(registry: Registry, entry: MissionEntry, raw: dict, cat) -> None:
    """Validate ``raw`` exactly as the command line reads a mission file, then replace the file. Nothing is written when it does not validate."""
    MissionProject.model_validate(raw)
    fd, tmp = tempfile.mkstemp(prefix=".mission-", suffix=".yaml", dir=entry.path.parent)
    os.close(fd)
    try:
        write_yaml(tmp, raw, header=HEADER)
        cat.load_file(tmp, "gencube.mission/1")
        os.replace(tmp, entry.path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    entry.name = str((raw.get("identity") or {}).get("name") or raw["id"])
    entry.size, entry.profile = str(raw.get("size") or ""), str(raw.get("profile") or "")


def copy_for_edit(registry: Registry, entry: MissionEntry, cat) -> MissionEntry:
    """Copy a mission and its companion files into the work folder under a new id, and register the copy."""
    raw = read_raw(entry.path)
    base, n = f"{raw['id']}-edit", 1
    new_id = base
    while (registry.workdir / "missions" / new_id).exists() or new_id in registry.entries:
        n += 1
        new_id = f"{base}-{n}"
    raw["id"] = new_id
    identity = raw.setdefault("identity", {})
    identity["name"] = f"{identity.get('name') or entry.name} (copy)"
    folder = registry.workdir / "missions" / new_id
    folder.mkdir(parents=True, exist_ok=True)
    for kind, name in (("engineering", "engineering.yaml"), ("regulatory_inputs", "regulatory_inputs.yaml"), ("bindings", "fsw_bindings.yaml")):
        src = getattr(entry, kind)
        if src is not None and Path(src).is_file():
            shutil.copyfile(src, folder / name)
    return registry.store(raw, cat)


# -- values -----------------------------------------------------------------------------------------
def _num(text) -> float | None:
    text = str(text or "").strip().replace(",", ".")
    if not text:
        return None
    return float(text)


def _value(old, new, unit: str):
    """A recorded value for the mission file. An unchanged value keeps its note and confidence."""
    if new is None:
        return None
    if isinstance(old, dict) and old.get("value") == new:
        return old
    return {"value": new, "unit": unit, "confidence": "assumed", "note": WEB_NOTE}


def shown(value) -> str:
    """The number of a recorded value, for a form field."""
    if isinstance(value, dict):
        value = value.get("value")
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _set(target: dict, key: str, value) -> None:
    if value is None or value == "" or value == [] or value == {}:
        target.pop(key, None)
    else:
        target[key] = value


# -- edits ------------------------------------------------------------------------------------------
def update_mission(raw: dict, form) -> dict:
    out = copy.deepcopy(raw)
    name = str(form.get("name") or "").strip()
    if name:
        out.setdefault("identity", {})["name"] = name
    size = form.get("size") or out.get("size") or "3U"
    out["size"] = size
    _set(out, "custom_size", True if size == "4U" else None)
    out["profile"] = form.get("profile") or out.get("profile")
    orbit = dict(out.get("orbit") or {})
    orbit["type"] = form.get("orbit_type") or "undecided"
    for key, unit in (("altitude_km", "km"), ("inclination_deg", "deg"), ("lifetime_years", "a")):
        _set(orbit, key, _value(orbit.get(key), _num(form.get(key)), unit))
    _set(orbit, "ltan", str(form.get("ltan") or "").strip())
    out["orbit"] = orbit
    return out


def update_payload(raw: dict, form) -> dict:
    """The payload needs, against a payload contract. An empty name removes the payload from the mission."""
    out = copy.deepcopy(raw)
    name = str(form.get("payload_name") or "").strip()
    if not name:
        out.pop("payload", None)
        for mode in ((out.get("operations") or {}).get("modes") or {}).values():
            (mode.get("power_w") or {}).pop("payload", None)
        out["harness"] = [h for h in out.get("harness") or [] if "payload" not in (_end(h.get("from")), _end(h.get("to")))]
        if not out["harness"]:
            out.pop("harness")
        return out
    old = dict(out.get("payload") or {})
    pay = dict(old)
    pay["name"] = name
    pay["contract"] = str(form.get("contract") or old.get("contract") or "").strip()
    if not pay["contract"]:
        raise ValueError("contract")
    _set(pay, "mass", _value(old.get("mass"), _num(form.get("mass_g")), "g"))
    dims = [_num(form.get(f"volume_{axis}")) for axis in "xyz"]
    _set(pay, "volume_mm", _value(old.get("volume_mm"), dims, "mm") if all(d is not None for d in dims) else None)
    power = {}
    for rail in RAILS:
        v = _value((old.get("power") or {}).get(rail), _num(form.get(f"power_{rail}")), "W")
        if v is not None:
            power[rail] = v
    _set(pay, "power", power)
    getlist = getattr(form, "getlist", None)
    chosen = list(getlist("data_interfaces")) if getlist else list(form.get("data_interfaces") or [])
    _set(pay, "data_interfaces", [p for p in PORT_CLASSES if p in chosen])
    thermal = form.get("thermal_class") or "unknown"
    _set(pay, "thermal_class", None if thermal == "unknown" else thermal)
    out["payload"] = pay
    return out


def _end(text) -> str:
    return str(text or "").split(".", 1)[0]


def is_board(part) -> bool:
    kind = part.stack.type
    if kind == "PC104-H1H2":
        return True
    if kind == "none":
        return False
    return str(part.category) in BOARDS


def new_designator(raw: dict, category: str) -> str:
    taken = {p["designator"] for p in raw.get("parts") or []} | {"payload"}
    base = SHORT.get(category, "unit")
    name, n = base, 1
    while name in taken:
        n += 1
        name = f"{base}-{n}"
    return name


def add_part(raw: dict, part, designator: str | None = None, stack: str | None = None, slot: str | None = None) -> tuple[dict, str]:
    """Add a catalogue part. A stack board goes on top of the first stack unless ``stack`` names another; other parts take ``slot``."""
    out = copy.deepcopy(raw)
    parts = out.setdefault("parts", [])
    designator = (designator or "").strip().lower() or new_designator(out, str(part.category))
    row: dict = {"designator": designator, "part": part.id}
    if stack == "" or (stack is None and not is_board(part)):
        _set(row, "slot", (slot or "").strip())
    else:
        name = stack or next((p["stack"] for p in parts if p.get("stack")), "main")
        row["stack"] = name
        row["position"] = max([p.get("position") or 0 for p in parts if p.get("stack") == name], default=0) + 1
    parts.append(row)
    return out, designator


def replace_part(raw: dict, designator: str, part) -> dict:
    """Put another catalogue part in the place of ``designator``. Position, slot and mode powers stay; options and the adapter go."""
    out = copy.deepcopy(raw)
    for row in out.get("parts") or []:
        if row["designator"] == designator:
            row["part"] = part.id
            row.pop("options", None)
            row.pop("adapter", None)
            return out
    raise KeyError(designator)


def remove_part(raw: dict, designator: str) -> tuple[dict, list[str]]:
    """Remove a part with what refers to it: its mode powers, the harness entries that end on it, its radio links. Returns what else went."""
    out = copy.deepcopy(raw)
    gone = next((p for p in out.get("parts") or [] if p["designator"] == designator), None)
    if gone is None:
        raise KeyError(designator)
    out["parts"] = [p for p in out["parts"] if p["designator"] != designator]
    if gone.get("stack"):
        for n, row in enumerate(sorted((p for p in out["parts"] if p.get("stack") == gone["stack"]), key=lambda p: p.get("position") or 10**6), 1):
            row["position"] = n
    also: list[str] = []
    for mode_id, mode in ((out.get("operations") or {}).get("modes") or {}).items():
        if designator in (mode.get("power_w") or {}):
            del mode["power_w"][designator]
            also.append(f"mode {mode_id}")
    kept = []
    for h in out.get("harness") or []:
        if designator in (_end(h.get("from")), _end(h.get("to"))):
            also.append(f"harness {h.get('id')}")
        else:
            kept.append(h)
    if "harness" in out:
        _set(out, "harness", kept)
    for link in out.get("radio_plan") or []:
        if link.get("radio") == designator:
            link.pop("radio")
            also.append(f"radio link {link.get('id')}")
    return out, also


def move_part(raw: dict, designator: str, step: int) -> dict:
    """Move a stack board one place towards the reference end (-1) or away from it (+1)."""
    out = copy.deepcopy(raw)
    row = next((p for p in out.get("parts") or [] if p["designator"] == designator and p.get("stack")), None)
    if row is None:
        raise KeyError(designator)
    stack = sorted((p for p in out["parts"] if p.get("stack") == row["stack"]), key=lambda p: p.get("position") or 10**6)
    i = stack.index(row)
    j = i + (1 if step > 0 else -1)
    if 0 <= j < len(stack):
        stack[i], stack[j] = stack[j], stack[i]
    for n, p in enumerate(stack, 1):
        p["position"] = n
    return out


def set_options(raw: dict, designator: str, chosen: dict[str, str]) -> dict:
    out = copy.deepcopy(raw)
    for row in out.get("parts") or []:
        if row["designator"] == designator:
            _set(row, "options", {k: v for k, v in chosen.items() if v})
            return out
    raise KeyError(designator)


# -- trials -----------------------------------------------------------------------------------------
@dataclass
class Trial:
    """One catalogue part tried against the design as it stands."""

    part_id: str
    vendor: str
    model: str
    category: str
    status: str = S.MEETS
    new: list[dict[str, str]] = field(default_factory=list)       # findings the part would add, as {"status", "en", "fr"}
    cleared: list[dict[str, str]] = field(default_factory=list)   # findings the part would remove
    error: str | None = None                                      # the trial could not be run
    complete: bool = False                                        # every data group of the record is held
    current: bool = False                                         # the part now in the place being changed
    board: bool = False
    thin: bool = False                                            # no new finding only because the record lacks the data to check


def _open(design) -> list:
    return [n for n in design.notes if n.severity in ("error", "warning")]


def _key(note) -> tuple:
    return (note.code, note.part)


def difference(base, trial) -> tuple[list, list]:
    """Findings of ``trial`` that ``base`` does not have, and the reverse, counted by code and unit so that a changed number is not a new finding."""
    b, t = Counter(_key(n) for n in _open(base)), Counter(_key(n) for n in _open(trial))
    new, seen = [], Counter()
    for n in _open(trial):
        seen[_key(n)] += 1
        if seen[_key(n)] > b[_key(n)]:
            new.append(n)
    cleared, seen = [], Counter()
    for n in _open(base):
        seen[_key(n)] += 1
        if seen[_key(n)] > t[_key(n)]:
            cleared.append(n)
    return new, cleared


def _line(note) -> dict[str, str]:
    return {"status": S.configurator_finding(note.code, note.severity), "code": note.code, "en": note.text("en"), "fr": note.text("fr")}


def run(cat, raw: dict):
    from ..configurator import Parameters, configure

    return configure(cat, MissionProject.model_validate(raw), Parameters())


def try_parts(cat, raw: dict, base, rows: list[dict], categories: tuple[str, ...], replace: str | None = None) -> list[Trial]:
    """Try every catalogue part of ``categories`` in the mission: in the place of ``replace``, or as one more part.

    ``rows`` are the lines of the catalogue page (id, vendor, model, category, complete). ``base`` is the design now.
    """
    current = next((p["part"] for p in raw.get("parts") or [] if p["designator"] == replace), None) if replace else None
    out: list[Trial] = []
    for r in rows:
        if r.get("error") or r["category"] not in categories:
            continue
        trial = Trial(r["id"], r["vendor"], r["model"], r["category"], complete=bool(r.get("complete")), current=r["id"] == current)
        try:
            part = cat.part(r["id"])
            trial.board = is_board(part)
            if trial.current:
                out.append(trial)
                continue
            candidate = replace_part(raw, replace, part) if replace else add_part(raw, part)[0]
            new, cleared = difference(base, run(cat, candidate))
        except GencubeError as exc:
            trial.status, trial.error = S.FAILS, exc.message("en")
        except Exception as exc:   # a record the configurator cannot take is shown as such, never as a fit
            trial.status, trial.error = S.UNCHECKABLE, str(exc)[:300]
        else:
            trial.new, trial.cleared = [_line(n) for n in new], [_line(n) for n in cleared]
            trial.status = S.worst(line["status"] for line in trial.new) if trial.new else S.MEETS
            if trial.status == S.MEETS and not trial.complete:
                # no new finding, but the record is not complete: a check that had no data to work on is not a pass
                trial.status, trial.thin = S.UNKNOWN, True
        out.append(trial)
    out.sort(key=lambda x: (not x.current, RANK.get(x.status, 9), x.vendor.lower(), x.model.lower()))
    return out


def part_rows(cat, raw: dict, base) -> list[dict]:
    """The parts of the mission, each with the worst open finding that names it."""
    by_unit: dict[str, list] = {}
    for n in _open(base):
        if n.part:
            by_unit.setdefault(n.part, []).append(n)
    stacks: dict[str, list] = {}
    for p in raw.get("parts") or []:
        if p.get("stack"):
            stacks.setdefault(p["stack"], []).append(p)
    out = []
    for p in sorted(raw.get("parts") or [], key=lambda p: (p.get("stack") is None, p.get("stack") or "", p.get("position") or 10**6)):
        row = {"designator": p["designator"], "part": p["part"], "stack": p.get("stack"), "position": p.get("position"), "slot": p.get("slot"),
               "quantity": p.get("quantity") or 1, "chosen": p.get("options") or {}, "options": {}, "vendor": "", "model": "", "category": "", "function": "other",
               "first": False, "last": False}
        try:
            part = cat.part(p["part"])
            row.update(vendor=part.identity.vendor, model=part.identity.model, category=str(part.category), function=FUNCTION_OF.get(str(part.category), "other"),
                       options={name: {"choices": list(o.choices), "default": o.default} for name, o in part.options.items()})
        except Exception as exc:
            row["error"] = str(exc)[:200]
        notes = by_unit.get(p["designator"], [])
        row["findings"] = [_line(n) for n in notes]
        row["status"] = S.worst(line["status"] for line in row["findings"]) if notes else S.MEETS
        if p.get("stack"):
            ordered = sorted(stacks[p["stack"]], key=lambda q: q.get("position") or 10**6)
            row["first"], row["last"] = ordered[0] is p, ordered[-1] is p
        out.append(row)
    return out


# -- mode table, harness, radio plan, ground stations -----------------------------------------------
DIRECTIONS = ("both", "uplink", "downlink")
LINK_STATES = ("placeholder", "requested", "coordinated", "licensed")
BLANK_ROWS = 2


def units(raw: dict) -> list[str]:
    """Designators a mode table or a harness entry can name: every part, then the payload."""
    out = [p["designator"] for p in raw.get("parts") or []]
    return out + (["payload"] if raw.get("payload") else [])


def _rows(form, prefix: str, fields: tuple[str, ...], limit: int = 80) -> list[dict[str, str]]:
    """Rows of a whole-table form (``<prefix>_<n>_<field>``), in order, without those ticked for removal or left without a first field."""
    out = []
    for n in range(limit):
        if f"{prefix}_{n}_{fields[0]}" not in form:
            break
        row = {f: str(form.get(f"{prefix}_{n}_{f}") or "").strip() for f in fields}
        if form.get(f"{prefix}_{n}_remove") or not row[fields[0]]:
            continue
        out.append(row)
    return out


def _unique(rows: list[dict], key: str, what: str) -> None:
    seen = set()
    for r in rows:
        if r[key] in seen:
            raise ValueError(f"{what}: '{r[key]}' is used twice")
        seen.add(r[key])


def update_modes(raw: dict, form) -> dict:
    """The mode table from the grid form: one column per mode, one row per unit. An empty cell leaves the unit to its recorded load."""
    out = copy.deepcopy(raw)
    ops = out.setdefault("operations", {})
    old = ops.get("modes") or {}
    names = units(out)
    modes: dict[str, dict] = {}
    for n in range(40):
        if f"mode_{n}_id" not in form:
            break
        mid = str(form.get(f"mode_{n}_id") or "").strip().lower().replace(" ", "_")
        if not mid or form.get(f"mode_{n}_remove"):
            continue
        if mid in modes:
            raise ValueError(f"mode '{mid}' is used twice")
        was = old.get(str(form.get(f"mode_{n}_was") or mid)) or {}
        mode = {k: v for k, v in was.items() if k not in ("name", "duty", "power_w")}
        en, fr = str(form.get(f"mode_{n}_name_en") or "").strip(), str(form.get(f"mode_{n}_name_fr") or "").strip()
        if en or fr:
            mode["name"] = {"en": en or fr, "fr": fr or en}
        duty = _num(form.get(f"mode_{n}_duty"))
        if duty is not None:
            if not 0 <= duty <= 1:
                raise ValueError(f"mode '{mid}': the share of the orbit must be between 0 and 1")
            kept = was.get("duty")
            mode["duty"] = kept if isinstance(kept, dict) and kept.get("value") == duty else {"value": duty, "confidence": "assumed", "note": WEB_NOTE}
        power = {}
        for name in names:
            v = _value((was.get("power_w") or {}).get(name), _num(form.get(f"power_{n}_{name}")), "W")
            if v is not None:
                power[name] = v
        _set(mode, "power_w", power)
        modes[mid] = mode
    _set(ops, "modes", modes)
    first = str(form.get("initial_mode") or "").strip()
    _set(ops, "initial_mode", first if first in modes else None)
    if not ops:
        out.pop("operations")
    return out


def update_harness(raw: dict, form) -> dict:
    out = copy.deepcopy(raw)
    rows = _rows(form, "h", ("id", "from", "to", "port_class", "note"))
    _unique(rows, "id", "harness")
    known = set(units(out))
    for r in rows:
        for end in ("from", "to"):
            if _end(r[end]) not in known:
                raise ValueError(f"harness {r['id']}: '{r[end]}' is not a part of this mission")
    _set(out, "harness", [{k: v for k, v in r.items() if v} for r in rows])
    return out


def update_radio(raw: dict, form) -> dict:
    out = copy.deepcopy(raw)
    old = {l.get("id"): l for l in out.get("radio_plan") or []}
    rows = _rows(form, "r", ("id", "radio", "direction", "band", "service", "frequency_mhz", "bandwidth_khz", "status"))
    _unique(rows, "id", "radio plan")
    known = {p["designator"] for p in out.get("parts") or []}
    links = []
    for r in rows:
        if r["radio"] and r["radio"] not in known:
            raise ValueError(f"radio link {r['id']}: '{r['radio']}' is not a part of this mission")
        was = old.get(r["id"]) or {}
        link = {"id": r["id"], "direction": r["direction"] if r["direction"] in DIRECTIONS else "both"}
        for key in ("radio", "band", "service"):
            _set(link, key, r[key])
        _set(link, "frequency_mhz", _value(was.get("frequency_mhz"), _num(r["frequency_mhz"]), "MHz"))
        _set(link, "bandwidth_khz", _value(was.get("bandwidth_khz"), _num(r["bandwidth_khz"]), "kHz"))
        link["status"] = r["status"] if r["status"] in LINK_STATES else "placeholder"
        links.append(link)
    _set(out, "radio_plan", links)
    return out


def update_stations(raw: dict, form) -> dict:
    out = copy.deepcopy(raw)
    rows = _rows(form, "g", ("name", "latitude_deg", "longitude_deg", "altitude_m", "bands", "operator"))
    stations = []
    for r in rows:
        st: dict = {"name": r["name"]}
        lat, lon = _num(r["latitude_deg"]), _num(r["longitude_deg"])
        if lat is not None and not -90 <= lat <= 90:
            raise ValueError(f"station {r['name']}: latitude must be between -90 and 90")
        if lon is not None and not -180 <= lon <= 360:
            raise ValueError(f"station {r['name']}: longitude must be between -180 and 360")
        for key, v in (("latitude_deg", lat), ("longitude_deg", lon), ("altitude_m", _num(r["altitude_m"]))):
            _set(st, key, v)
        _set(st, "bands", [b.strip() for b in r["bands"].replace(";", ",").split(",") if b.strip()])
        _set(st, "operator", r["operator"])
        stations.append(st)
    _set(out, "ground_stations", stations)
    return out
