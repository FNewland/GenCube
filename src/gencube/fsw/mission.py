"""Mission-level generator: reads a MissionProject and writes the flight-software configuration tree.

Output tree: unit list with bus addresses from the design, mode table, FDIR limit table skeleton,
housekeeping structure definitions and rates, PUS-C mapping table, XTCE database, F Prime components
and topology fragment, unit simulators, and a report of what is missing or hand-written.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from gencube.core import Catalogue, MissionProject, apply_options, read_yaml, write_yaml
from gencube.core.errors import GencubeError, TierError
from gencube.core.values import local

from . import GENERATOR, fprime, simgen, xtce
from .engine import pick_transport
from .i18n import t
from .model import UnitModel, build_model, camel
from .pus import mapping_markdown, pus_rows, rows_as_dicts
from .records import FswError, ProtocolStore
from .spec import load_spec
from .validate import validate_protocol

BINDINGS_SCHEMA = "gencube.fsw.bindings/1"


@dataclass
class Unit:
    designator: str
    number: int
    part: str | None
    category: str | None
    protocol_id: str | None = None
    protocol: Any = None
    model: UnitModel | None = None
    tier: str = "public"
    stand_in: bool = False
    transport: str | None = None
    bus: str | None = None
    bus_instance: str | None = None
    address: int | None = None
    address_source: str | None = None
    status: str = "ok"          # ok, no_protocol, no_part
    needs: list[str] = field(default_factory=list)
    note: str | None = None


def load_bindings(path: str | Path | None) -> dict:
    if not path:
        return {"units": {}, "extra_units": []}
    raw = read_yaml(path)
    if raw.get("schema") != BINDINGS_SCHEMA:
        raise GencubeError("error.wrong_schema", path=str(path), schema=str(raw.get("schema")), expected=BINDINGS_SCHEMA)
    raw.setdefault("units", {})
    raw.setdefault("extra_units", [])
    return raw


_NO_SOFTWARE = {"structure", "solar_panel", "antenna", "harness_adapter", "adapter_board", "mechanical_adapter", "none", "load_board", "power_system", "computer", "obc"}


def resolve_units(mission: MissionProject, cat: Catalogue, store: ProtocolStore, bindings: dict | None = None) -> list[Unit]:
    """The mission's units with their protocol record, bus and address. A unit without a record is kept and marked."""
    bindings = bindings or {"units": {}, "extra_units": []}
    units: list[Unit] = []
    entries: list[tuple[str, str | None, dict, dict]] = [(sp.designator, sp.part, dict(sp.options), bindings["units"].get(sp.designator, {})) for sp in mission.parts]
    entries += [(e["designator"], e.get("part"), {}, e) for e in bindings["extra_units"]]
    number = 0
    for designator, part_id, options, bind in entries:
        part = None
        if part_id:
            try:
                part = apply_options(cat.part(part_id), options)
            except GencubeError:
                part = None
        category = str(part.category) if part is not None else bind.get("category")
        protocol_id = bind.get("protocol") or (part.protocol if part is not None else None)
        if protocol_id is None and part_id and store.has(part_id):
            protocol_id = part_id
        if protocol_id is None and category in _NO_SOFTWARE and not bind:
            continue
        number += 1
        unit = Unit(designator, number, part_id, category, protocol_id, stand_in=bool(bind.get("stand_in")), note=bind.get("note"))
        if part_id and part is None:
            unit.status = "no_part"
        if protocol_id is None or not store.has(protocol_id):
            unit.status = "no_protocol" if unit.status == "ok" else unit.status
            if part is not None:
                for item in part.completeness.command_set.needs_upload:
                    unit.needs.append(f"{item.item}" + (f" ({item.vendor_document})" if item.vendor_document else ""))
            if protocol_id and not store.has(protocol_id):
                unit.needs.append(f"protocol record {protocol_id}")
            unit.protocol_id = protocol_id
            units.append(unit)
            continue
        unit.protocol = store.load(protocol_id)
        unit.tier = store.tier(protocol_id)
        unit.model = build_model(unit.protocol)
        unit.category = unit.category or str(unit.protocol.unit_class)
        tname, tr = pick_transport(unit.protocol, bind.get("transport"), options)
        unit.transport, unit.bus = tname, (str(tr.bus) if tr is not None else None)
        b = bind.get("bus") or {}
        if "address" in b:
            unit.address, unit.address_source = int(b["address"]), "bindings"
        unit.bus_instance = b.get("instance")
        if part is not None and unit.address is None:
            for bus in part.buses:
                if str(bus.type) != unit.bus:
                    continue
                value = bus.address if bus.address is not None else bus.node_id
                if value is not None and value.value is not None:
                    unit.address, unit.address_source = int(value.value), f"part:{part_id}"
                unit.bus_instance = unit.bus_instance or (str(bus.instance) if bus.instance else None)
                break
        if unit.address is None and tr is not None and tr.address is not None and tr.address.value is not None:
            unit.address, unit.address_source = int(tr.address.value), f"protocol:{protocol_id}"
        if unit.address is None and unit.bus in ("i2c", "can"):
            unit.needs.append("bus address")
        units.append(unit)
    return units


def _unit_rows(units: list[Unit]) -> list[dict]:
    rows = []
    for u in units:
        rows.append({"designator": u.designator, "number": u.number, "part": u.part, "category": u.category, "protocol": u.protocol_id,
                     "tier": u.tier if u.protocol is not None else None, "stand_in": u.stand_in, "status": u.status,
                     "component": u.model.component if u.model else None, "instance": camel(u.designator),
                     "transport": u.transport, "bus": u.bus, "bus_instance": u.bus_instance,
                     "address": u.address, "address_hex": (f"0x{u.address:02X}" if u.address is not None else None), "address_source": u.address_source,
                     "needs": u.needs, **({"note": u.note} if u.note else {})})
    return rows


def _mode_table(mission: MissionProject, units: list[Unit]) -> dict:
    modes = {}
    for mode_id, mode in mission.operations.modes.items():
        states = {}
        for u in units:
            value = mode.power_w.get(u.designator)
            states[u.designator] = None if value is None or value.value is None else ("on" if float(value.value) > 0 else "off")
        modes[mode_id] = {"name": {"en": local(mode.name, "en"), "fr": local(mode.name, "fr")}, "units": states}
    return {"schema": "gencube.fsw.mode_table/1", "mission": mission.id, "initial_mode": mission.operations.initial_mode,
            "note": "on or off is taken from the mission's power per mode; null means the mission file does not say and the team must decide.",
            "modes": modes}


def _fdir(units: list[Unit]) -> dict:
    rows = []
    for u in units:
        if u.model is None:
            continue
        rows.append({"unit": u.designator, "check": "unit_silent", "parameter": None, "low": None, "high": None, "count": None, "action": None})
        for ch in u.model.channels:
            if ch.class_field and ch.unit in ("V", "A", "degC", "rad/s", "%"):
                rows.append({"unit": u.designator, "check": "limit", "parameter": ch.name, "class_field": ch.class_field, "unit_of_measure": ch.unit,
                             "low": None, "high": None, "count": None, "action": None})
    return {"schema": "gencube.fsw.fdir_limits/1",
            "note": "Skeleton. Limits, persistence counts and actions are null until the team sets them from the unit datasheets and the analyses; nothing here is a recommended value.",
            "actions": ["report", "retry", "power_cycle_unit", "switch_to_redundant", "safe_mode"], "limits": rows}


def _housekeeping(units: list[Unit]) -> dict:
    structures = []
    for u in units:
        if u.model is None:
            continue
        for it in u.model.items:
            if not it.channels:
                continue
            structures.append({"structure_id": u.number * 256 + it.number, "unit": u.designator, "item": it.name, "period_s": it.period_s,
                               "source": "polled" if it.polled else "stream", "size_bytes": sum(c.raw_bits for c in it.channels) // 8,
                               "parameters": [{"name": c.name, "parameter_id": u.number * 4096 + c.number, "type": c.raw_type, "bits": c.raw_bits, "unit": c.unit,
                                               **({"class_field": c.class_field} if c.class_field else {}),
                                               **({"calibration": c.coefficients} if c.conv_kind in ("linear", "polynomial") else {})} for c in it.channels]})
    return {"schema": "gencube.fsw.housekeeping/1",
            "note": "Raw values, most significant byte first, one byte-aligned slot per parameter. period_s null: reported on request only.",
            "structures": structures}


def _dictionary(units: list[Unit]) -> dict:
    out = {}
    for u in units:
        if u.model is None:
            continue
        base = 0x01000000 + u.number * 0x10000
        out[u.designator] = {
            "component": u.model.component, "base_id": base,
            "commands": [{"name": c.name, "opcode": base + c.number, "kind": c.kind, "class_op": c.class_op, "pattern": c.pattern,
                          "args": [{"name": a.name, "type": a.fpp_type, "unit": a.unit} for a in c.args]} for c in u.model.commands + u.model.pattern_commands],
            "telemetry": [{"name": c.name, "id": base + c.number - 1, "type": c.fpp_type, "unit": c.unit, "class_field": c.class_field} for c in u.model.channels],
            "events": [{"name": e[0], "id": base + k, "severity": e[1]} for k, e in enumerate(fprime.EVENTS)],
        }
    return {"schema": "gencube.fsw.dictionary/1", "note": "Identifiers as the generated FPP assigns them. The F Prime JSON dictionary is made by fpp-to-dict from the topology.", "units": out}


def generate_mission(mission_path: str | Path, out_dir: str | Path, cat: Catalogue | None = None, store: ProtocolStore | None = None,
                     bindings_path: str | Path | None = None, lang: str | None = None, fprime_root: str | Path | None = None) -> dict:
    """Write the whole tree under ``out_dir``. Returns a summary. Refuses to write output of private records under the repository."""
    cat = cat or Catalogue()
    store = store or ProtocolStore(cat.root, cat.private.root if cat.private else None, use_private=cat.private is not None)
    mission: MissionProject = cat.load_file(mission_path, "gencube.mission/1")  # type: ignore[assignment]
    lang = lang or mission.language
    units = resolve_units(mission, cat, store, load_bindings(bindings_path))
    out = Path(out_dir)
    blocked = store.guard_output(out, [u.protocol_id for u in units if u.protocol is not None])
    if blocked:
        raise FswError("fsw.error.private_output", records=", ".join(blocked), path=str(out))
    out.mkdir(parents=True, exist_ok=True)
    private = any(u.tier == "private" for u in units if u.protocol is not None)
    spec = load_spec(cat.root)
    head = f"Generated by {GENERATOR} from {Path(mission_path).name}. Do not edit; change the mission file or the unit records and generate again."
    if private:
        head += "\nPRIVATE TIER: built from private unit records. Keep outside the repository."
    write_yaml(out / "units.yaml", {"schema": "gencube.fsw.units/1", "mission": mission.id, "profile": mission.profile, "units": _unit_rows(units)}, head)
    write_yaml(out / "mode_table.yaml", _mode_table(mission, units), head)
    write_yaml(out / "fdir_limits.yaml", _fdir(units), head)
    write_yaml(out / "housekeeping.yaml", _housekeeping(units), head)
    write_yaml(out / "dictionary.yaml", _dictionary(units), head)
    ready = [u for u in units if u.model is not None]
    rows = []
    xunits = []
    for u in ready:
        r = pus_rows(u.designator, u.number, u.model, spec)
        rows += r
        xunits.append((u.designator, u.number, u.model, r))
    write_yaml(out / "pus_mapping.yaml", {"schema": "gencube.fsw.pus_table/1", "confidence": "assumed", "rows": rows_as_dicts(rows)}, head)
    (out / "pus_mapping.md").write_text(mapping_markdown(rows, lang, spec), encoding="utf-8")
    xpath = xtce.write_xtce(xtce.build_xtce(mission.id, xunits, lang, mission.identity.date, mission.identity.version), out / "xtce" / f"{mission.id}.xtce.xml")
    fp = out / "fprime"
    reports, hooks, fpp_files, top_units, done = {}, [], [], [], set()
    for u in ready:
        rep = validate_protocol(u.protocol, spec)
        reports[u.designator] = {"record": u.protocol_id, "valid": rep.ok, "errors": [f.line(lang) for f in rep.errors],
                                 "class_operations_missing": rep.missing_ops, "class_fields_missing": rep.missing_fields}
        if u.protocol_id not in done:
            info = fprime.write_component(u.model, fp, u.transport, lang)
            fpp_files.append(info["folder"] / f"{u.model.component}.fpp")
            for h in info["hooks"]:
                hooks.append({"unit_record": u.protocol_id, **h})
            simgen.write_simulator(u.protocol, out / "simulators", u.tier == "private")
            done.add(u.protocol_id)
        top_units.append({"designator": u.designator, "component": u.model.component, "bus": u.bus, "bus_instance": u.bus_instance, "address": u.address, "number": u.number})
    lib_src = cat.root / "fsw"
    if (lib_src / "GenCube").is_dir():
        shutil.copytree(lib_src / "GenCube", fp / "GenCube", dirs_exist_ok=True)
        shutil.copytree(lib_src / "lib" / "gencube_dm", fp / "lib" / "gencube_dm", dirs_exist_ok=True)
    if top_units:
        (fp / "Top").mkdir(parents=True, exist_ok=True)
        (fp / "Top" / "units.fpp").write_text(fprime.topology_fpp(mission.id, top_units), encoding="utf-8")
        fpp_files.append(fp / "Top" / "units.fpp")
    lines = [f"# {t('fsw.hooks.title', lang)}", "", t("fsw.hooks.intro", lang), "", f"| {t('fsw.hooks.col.record', lang)} | {t('fsw.hooks.col.hook', lang)} | {t('fsw.hooks.col.what', lang)} | {t('fsw.hooks.col.where', lang)} |", "|---|---|---|---|"]
    lines += [f"| {h['unit_record']} | {h['hook']} | {h['what']} | {h['where']} |" for h in hooks]
    (out / "HOOKS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    fpp_result = None
    if fprime_root and fpp_files:
        code, text = fprime.fpp_check(fpp_files, fprime_root, fp / "GenCube")
        fpp_result = {"exit_code": code, "output": text}
    missing = [{"designator": u.designator, "part": u.part, "status": u.status, "needs": u.needs} for u in units if u.model is None]
    summary = {"schema": "gencube.fsw.report/1", "mission": mission.id, "language": lang, "private_records_used": private,
               "units_generated": len(ready), "units_without_record": missing, "stand_ins": [u.designator for u in ready if u.stand_in],
               # a stand-in record describes no real unit, so a configuration that uses one is incomplete
               "incomplete": bool(missing) or any(u.needs for u in ready) or any(u.stand_in for u in ready), "needs": {u.designator: u.needs for u in ready if u.needs},
               "validation": reports, "hand_written_hooks": len(hooks), "fpp_check": fpp_result,
               "compiled": False, "note": "Generated FPP is checked with fpp-check only when --fprime-root is given. Generated C++ is not compiled by the generator."}
    write_yaml(out / "report.yaml", summary, head)
    readme = [f"# {t('fsw.readme.title', lang, mission=mission.identity.name)}", "", t("fsw.readme.intro", lang, generator=GENERATOR, mission=Path(mission_path).name), ""]
    for name in ("units.yaml", "mode_table.yaml", "fdir_limits.yaml", "housekeeping.yaml", "dictionary.yaml", "pus_mapping.yaml", "xtce", "fprime", "simulators", "HOOKS.md", "report.yaml"):
        readme.append(f"- `{name}`: {t('fsw.readme.file.' + name.split('.')[0].lower(), lang)}")
    stand_ins = [u.designator for u in ready if u.stand_in]
    readme += ["", t("fsw.readme.incomplete", lang, count=len(missing)) if missing
               else t("fsw.readme.stand_in_incomplete", lang, count=len(stand_ins)) if stand_ins else t("fsw.readme.complete", lang)]
    readme += [f"- {m['designator']} ({m['part']}): {'; '.join(m['needs']) or m['status']}" for m in missing]
    if any(u.stand_in for u in ready):
        readme += ["", t("fsw.readme.stand_in", lang, units=", ".join(u.designator for u in ready if u.stand_in))]
    if private:
        readme += ["", t("fsw.readme.private", lang)]
    readme += ["", t("fsw.readme.vendor", lang), "", t("fsw.legal_notice", lang), ""]
    (out / "README.md").write_text("\n".join(readme), encoding="utf-8")
    return {**summary, "out": str(out), "xtce": str(xpath), "units": _unit_rows(units)}
