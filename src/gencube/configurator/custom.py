"""The custom-part workflow: a template record for a team's own board or unit, and a check
that says what the configurator still needs from it."""

from __future__ import annotations

from pathlib import Path

from ..core import Catalogue, GencubeError, check_boards
from ..core.io import read_yaml, validate
from ..core.part import PartRecord, slugify
from ..core.vocab import BusType, Category, ExportStatus, Fitted, GroundingClass, GroupState, ThermalClass
from .text import t

KINDS = ("board", "unit")


def new_part_template(part_id: str, kind: str = "board", vendor: str = "Team", model: str | None = None, category: str = "custom", profile: str = "GC-A", lang: str = "en") -> str:
    """Return the text of a template part record. It is valid as written, and ``check_part`` lists what to fill in."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    Category(category)
    part_id = part_id if part_id == slugify(part_id) or "." in part_id else slugify(part_id)
    model = model or part_id

    def c(key: str, **params) -> str:
        return "\n".join("# " + line for line in t(f"template.{key}", lang, **params).split("\n"))

    q = lambda s: '"' + str(s).replace('"', "'") + '"'  # noqa: E731
    lines = [c("header", part=part_id, profile=profile), "schema: gencube.part/1", f"id: {part_id}",
             f"identity: {{vendor: {q(vendor)}, model: {q(model)}, variant: null, revision: \"A\"}}", c("identity"),
             f"category: {category}", "summary: {en: \"\", fr: \"\"}", "open_hardware: false", "licence: null", c("provenance"),
             "provenance:", f"  source: {{title: {q(model + ' design data')}, rev: \"A\"}}", "  confidence: confirmed", ""]
    if kind == "board":
        lines += [c("stack", profile=profile), "stack:", "  type: PC104-H1H2", "  stack_through: true", "  pins:",
                  "    H1-41: {function: I2C_A_SDA, vendor_name: SDA, direction: bidir}", "    H1-43: {function: I2C_A_SCL, vendor_name: SCL, direction: bidir}",
                  "    H2-27: {function: P3V3, vendor_name: \"3V3\", direction: in, voltage: [3.0, 3.6]}", "    H2-28: {function: P3V3, vendor_name: \"3V3\", direction: in, voltage: [3.0, 3.6]}",
                  "    H2-29: {function: GND, vendor_name: GND}", "    H2-30: {function: GND, vendor_name: GND}", "    H2-32: {function: GND, vendor_name: GND}",
                  "ports:", "  stack: {port_class: P7, connector: stack}", c("buses_board"), "buses:",
                  "  - {type: i2c, instance: A, connector: stack, address: null, pullups: not_fitted}", ""]
    else:
        lines += [c("unit"), "stack: {type: none}", "connectors:", "  J1:", "    function: \"power and data\"", "    type: null", "    pins:",
                  "      \"1\": {function: P5V, vendor_name: \"5V\", direction: in, voltage: [4.75, 5.25]}", "      \"2\": {function: GND, vendor_name: GND}",
                  "      \"3\": {function: CAN_A_H, vendor_name: CANH}", "      \"4\": {function: CAN_A_L, vendor_name: CANL}",
                  "ports:", "  main: {port_class: P3, connector: J1}", c("buses_unit"), "buses:",
                  "  - {type: can, instance: A, connector: J1, node_id: null, termination: not_fitted}", ""]
    rail = "P3V3" if kind == "board" else "P5V"
    volts = "[3.0, 3.6]" if kind == "board" else "[4.75, 5.25]"
    lines += [c("power"), "power:", f"  supplies: [{{name: \"{'3V3' if kind == 'board' else '5V'}\", rail: {rail}, voltage: {volts}, current_max: {{value: null, unit: A}}}}]",
              "  loads:", "    nominal: {value: null, unit: W}", "", c("mechanical"), "mechanical:",
              "  hole_pattern: pc104" if kind == "board" else "  mounting: null", "  mass: {value: null, unit: g}", "  size_mm: {value: null, unit: mm}"]
    if kind == "board":
        lines += ["  height_above_mm: {value: null, unit: mm}", "  height_below_mm: {value: null, unit: mm}"]
    lines += ["", c("thermal"), "thermal:", "  operating: [null, null]", "  thermal_class: unknown", "  dissipation:", "    nominal: {value: null, unit: W}", "",
              c("grounding"), "grounding:", "  grounding_class: unknown", "", c("export"), "export_control: {status: unknown}", "", c("completeness"), "completeness:"]
    for group in ("pins", "electrical_limits", "grounding", "command_set", "mechanical_drawing", "thermal_limits"):
        lines.append(f"  {group}: {{status: missing, needs_upload: [{{item: \"group.{group}\", how_to_obtain: measure}}]}}")
    lines += ["  inhibits: {status: not_applicable}", "notes: []", ""]
    return "\n".join(lines)


def check_part(cat: Catalogue, path: str | Path, profile_id: str = "GC-A", lang: str = "en") -> dict:
    """Validate a team's part file and list what the configurator still needs from it.

    Returns ``{"valid", "id", "kind", "missing": [...], "warnings": [...], "ready"}``; each entry is a
    mapping with ``key`` and ``text``. ``ready`` is true when nothing is missing.
    """
    out: dict = {"path": str(path), "valid": False, "id": None, "kind": None, "missing": [], "warnings": [], "ready": False}

    def add(kind: str, key: str, **params) -> None:
        out[kind].append({"key": key, "text": t(f"custom.{key}", lang, **params)})

    try:
        part: PartRecord = validate(read_yaml(path), str(path), "gencube.part/1")  # type: ignore[assignment]
    except GencubeError as exc:
        out["missing"].append({"key": "invalid", "text": exc.message(lang)})
        return out
    out.update(valid=True, id=part.id)
    board = part.stack.type == "PC104-H1H2"
    out["kind"] = "board" if board else "unit"
    if not (part.provenance.source and part.provenance.source.title):
        add("missing", "source")
    if not part.identity.revision:
        add("warnings", "revision")
    if board:
        if not part.stack.pins:
            add("missing", "stack_pins")
        else:
            profile = cat.profile(profile_id)
            result = check_boards(profile, [(part.id, part)])
            for f in result.findings:
                if f.code in ("core_violation", "rail_voltage_in", "rail_voltage_out"):
                    out["warnings"].append({"key": f.code, "text": f.message(lang)})
                elif f.code == "needs_confirmation":
                    out["missing"].append({"key": f.code, "text": f.message(lang)})
            proposal = result.adapters[part.id]
            add("warnings", "adapter", blank=t(f"blank.{proposal.blank}", lang), blocked=len(proposal.blocked_pins), mapped=len(proposal.mapped_pins))
            if not any(str(pa.function) == "GND" for pa in part.stack.pins.values()):
                add("missing", "no_ground")
        for name in ("height_above_mm", "height_below_mm"):
            if getattr(part.mechanical, name) is None or getattr(part.mechanical, name).value is None:
                add("missing", name)
    else:
        ports = {n: p for n, p in part.ports.items() if p.connector != "stack"}
        if not ports:
            add("missing", "ports")
        for name, port in ports.items():
            if not port.connector or not part.connectors[port.connector].pins:
                add("missing", "port_pins", port=name)
        if not part.mechanical.mounting:
            add("missing", "mounting")
    for bus in part.buses:
        if bus.type == BusType.i2c:
            if bus.address is None or bus.address.value is None:
                add("missing", "i2c_address")
            if bus.pullups == Fitted.unknown:
                add("missing", "i2c_pullups")
        if bus.type == BusType.can:
            if bus.node_id is None or bus.node_id.value is None:
                add("warnings", "can_node_id")
            if bus.termination == Fitted.unknown:
                add("missing", "can_termination")
    if not part.power.supplies or any(s.voltage is None or not s.voltage.known for s in part.power.supplies):
        add("missing", "supply_voltage")
    if not any(v.value is not None for v in part.power.loads.values()):
        add("missing", "power_loads")
    if part.mechanical.mass is None or part.mechanical.mass.value is None:
        add("missing", "mass")
    if part.mechanical.size_mm is None or part.mechanical.size_mm.value is None:
        add("missing", "size")
    if part.thermal.thermal_class in (None, ThermalClass.unknown):
        add("missing", "thermal_class")
    if part.thermal.operating is None or not part.thermal.operating.known:
        add("missing", "operating_range")
    if not any(v.value is not None for v in part.thermal.dissipation.values()) and not any(v.value is not None for v in part.power.loads.values()):
        add("missing", "dissipation")
    if part.grounding.grounding_class == GroundingClass.unknown:
        add("missing", "grounding_class")
    if part.export_control.status == ExportStatus.unknown:
        add("missing", "export_status")
    open_groups = [str(g) for g, gs in ((name, part.completeness.group(name)) for name in type(part.completeness).model_fields) if gs.status in (GroupState.missing, GroupState.partial)]
    if open_groups:
        add("missing", "completeness", groups=", ".join(t(f"group.{g}", lang) for g in open_groups))
    out["ready"] = not out["missing"]
    return out


def format_check(result: dict, lang: str = "en") -> str:
    lines = [t("custom.title", lang, path=result["path"], id=result["id"] or "?")]
    if not result["valid"]:
        lines += [t("custom.invalid", lang)] + ["  - " + m["text"] for m in result["missing"]]
        return "\n".join(lines)
    lines.append(t("custom.kind_" + result["kind"], lang))
    if result["missing"]:
        lines.append(t("custom.missing_header", lang, count=len(result["missing"])))
        lines += ["  - " + m["text"] for m in result["missing"]]
    if result["warnings"]:
        lines.append(t("custom.warnings_header", lang))
        lines += ["  - " + m["text"] for m in result["warnings"]]
    lines.append(t("custom.ready" if result["ready"] else "custom.not_ready", lang))
    return "\n".join(lines)
