"""PUS-C mapping table: service and subservice for every generic command and telemetry report of a mission."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .model import UnitModel
from .spec import Spec, load_spec


@dataclass
class PusRow:
    unit: str
    unit_number: int
    item: str            # command, telemetry item, pattern or "raw"
    kind: str            # command kind, "housekeeping", "raw" or "event"
    class_op: str | None
    direction: str       # TC or TM
    service: int
    subservice: int
    name: str
    identifier: str      # function_id, structure_id, parameter_id or device_id
    identifier_value: int | None


def pus_rows(designator: str, unit_number: int, model: UnitModel, spec: Spec | None = None) -> list[PusRow]:
    spec = spec or load_spec()
    rules = spec.pus["rules"]
    rows: list[PusRow] = []
    add = lambda item, kind, op, direction, rule, ident, value: rows.append(
        PusRow(designator, unit_number, item, kind, op, direction, int(rule["service"]), int(rule["subservice"]), rule["name"], ident, value))
    for cmd in model.commands + model.pattern_commands:
        fid = unit_number * 256 + cmd.number
        if cmd.pattern:
            add(cmd.name, "pattern", None, "TC", rules["pattern"]["request"], "function_id", fid)
            continue
        if cmd.class_op is None:
            add(cmd.name, "unit_specific", None, "TC", rules["unmapped_command"]["request"], "function_id", fid)
            continue
        rule = rules["operation_kinds"][cmd.kind]
        if cmd.kind == "parameter":
            add(cmd.name, cmd.kind, cmd.class_op, "TC", rule["also"], "function_id", fid)
            add(cmd.name, cmd.kind, cmd.class_op, "TC", rule["request"], "parameter_id", unit_number * 4096 + 2048 + cmd.number)
        else:
            add(cmd.name, cmd.kind, cmd.class_op, "TC", rules["operation_kinds"]["action" if cmd.kind == "query" else cmd.kind]["request"], "function_id", fid)
    item_numbers = {it.name: it.number for it in model.items}
    for it in model.items:
        sid = unit_number * 256 + it.number
        add(it.name, "housekeeping", None, "TM", rules["telemetry_item"]["report"], "structure_id", sid)
        for req in rules["telemetry_item"]["requests"]:
            add(it.name, "housekeeping", None, "TC", req, "structure_id", sid)
    for op, target in model.class_ops.items():
        if target in item_numbers:
            rule = rules["operation_kinds"]["query"]
            add(target, "query", op, "TC", rule["request"], "structure_id", unit_number * 256 + item_numbers[target])
    raw = rules["operation_kinds"]["raw"]
    add("raw", "raw", "raw", "TC", raw["request"], "device_id", unit_number)
    add("raw", "raw", "raw", "TC", raw["report_request"], "device_id", unit_number)
    add("raw", "raw", "raw", "TM", raw["report"], "device_id", unit_number)
    for ev in rules["events"]["reports"]:
        add(ev["event"], "event", None, "TM", ev, "device_id", unit_number)
    return rows


def rows_as_dicts(rows: list[PusRow]) -> list[dict]:
    return [asdict(r) for r in rows]


def mapping_markdown(rows: list[PusRow], lang: str, spec: Spec | None = None) -> str:
    """The mapping table with the rule that produced it, for the generated documentation."""
    from .i18n import t

    spec = spec or load_spec()
    rules = spec.pus["rules"]
    out = [f"# {t('pus.title', lang)}", "", t("pus.caveat", lang), "", f"## {t('pus.rule', lang)}", ""]
    out.append(f"- {rules['telemetry_item'][lang]}")
    for kind, rule in rules["operation_kinds"].items():
        out.append(f"- `{kind}`: {rule[lang]}")
    for key in ("unmapped_command", "pattern", "verification", "events", "monitoring"):
        out.append(f"- {rules[key][lang]}")
    out += ["", f"## {t('pus.identifiers', lang)}", ""]
    for name, ident in spec.pus["identifiers"].items():
        rule = f" (`{ident['rule']}`)" if "rule" in ident else ""
        out.append(f"- `{name}`{rule}: {ident[lang]}")
    out += ["", f"## {t('pus.table', lang)}", "", "| " + " | ".join(t(f"pus.col.{c}", lang) for c in ("unit", "item", "kind", "class_op", "packet", "name", "identifier")) + " |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        ident = f"{r.identifier} = {r.identifier_value}" if r.identifier_value is not None else r.identifier
        out.append(f"| {r.unit} | {r.item} | {r.kind} | {r.class_op or ''} | {r.direction}[{r.service},{r.subservice}] | {r.name} | {ident} |")
    return "\n".join(out) + "\n"
