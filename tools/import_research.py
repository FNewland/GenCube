#!/usr/bin/env python3
"""Import the YAML blocks of the vendor research notes into the PRIVATE store.

    python tools/import_research.py RESEARCH_DIR [--private DIR] [--matrix PIN_MATRIX.csv --headlines [--all-parts]]

Reads every ```yaml block of research notes 05, 06 and 07 and writes one private
PartRecord per part. Pin tables are recorded with the note's source reference and
confidence ``extracted`` (``second_hand`` where the note says so): they were read
by text extraction and are unverified until checked against the vendor document.

With --headlines, parts that are columns of the pin matrix also get a public
headline record in catalogue/parts/ (maker, model, category, mass, size, source
URL, export-control flag and the upload list; no pin table, no limits, no
commands). With --all-parts every imported part gets one. Nothing else from the
notes is written into the repository.

Fields of a note that have no place in the schema are kept as text in ``notes``,
so that nothing is lost. The script replaces its own earlier output.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gencube.core import Catalogue, GencubeError, PartRecord, slugify  # noqa: E402
from gencube.core.io import deep_merge, dump_model  # noqa: E402
from gencube.core.signals import (  # noqa: E402
    expand_pin_key, expand_signal_name, guess_function, parse_direction, parse_fitting, parse_voltage_range,
)
from gencube.core.vocab import function_kind  # noqa: E402

NOTES = ["05_can_csp_vendors_pinouts.md", "06_cskb_stack_vendors_pinouts.md", "07_units_adcs_radio_payload_prop.md"]

VENDORS = [
    "Kongsberg NanoAvionics", "AAC Clyde Space", "Clyde Space", "AAC Hyperion", "Rocket Lab (Sinclair)", "Space Inventor",
    "Alen Space", "NewSpace Systems", "Dawn Aerospace", "IQ Spacecom", "Simera Sense", "Lens R&D", "Stellenbosch/CubeSpace",
    "GomSpace", "Satlab", "Spacemanic", "Pumpkin", "ISISPACE", "EnduroSat", "CubeSpace", "SolarMEMS", "NovAtel", "CPUT",
    "Sodern", "Enpulsion", "ThrustMe", "DCUBED", "HPS",
]

#: first matching pattern gives the category; a part that matches none is recorded as custom, with a note
CATEGORY_RULES = [
    (r"NanoDock|TOTEM SDR motherboard", "carrier_board"),
    (r"Payload Controller board", "payload_processor"),
    (r"S-band / UHF Transceiver", "uhf_radio"),
    (r"NanoPower (P31u|P60|PDU|ACU)|EPS|PDU-P4|Starbuck", "eps"),
    (r"BPX|BP4|Battery Module", "battery"),
    (r"NanoMind|OBC|Motherboard|MBM2|Kryten|CubeComputer|CubeSat Kit Bus", "obc"),
    (r"AX100|TRXVU", "uhf_radio"),
    (r"AX2150|SRS-4|TXS|STX|S-band transceiver$", "sband_tx"),
    (r"X-band Transmitter|XLink-X", "xband_tx"),
    (r"ANT2000|AntS|Deployable Antenna", "antenna"),
    (r"GSW-600|RW-0|RW210|CubeWheel", "reaction_wheel"),
    (r"iMTQ", "magnetorquer"),
    (r"GPSRM|OEM719|GNSS200|Celeste", "gnss"),
    (r"NanoCam|MultiScape", "camera"),
]
CATEGORY_WORDS = {
    "wheel": "reaction_wheel", "adcs": "adcs_integrated", "star_tracker": "star_tracker", "sun_sensor": "sun_sensor",
    "gnss": "gnss", "magnetometer": "magnetometer", "antenna": "antenna", "camera": "camera", "propulsion": "propulsion",
    "deployable": "deployable",
}
EXPORT_WATCH = {"propulsion", "gnss", "star_tracker"}
BUS_TYPES = {
    "i2c": "i2c", "can": "can", "can fd": "can", "uart": "uart", "rs-422": "rs422", "rs422": "rs422", "rs-485": "rs485",
    "rs485": "rs485", "spi": "spi", "usb": "usb", "spacewire": "spacewire", "ethernet": "ethernet", "lvds": "lvds",
    "analog": "analogue", "analogue": "analogue",
}


class Stats:
    def __init__(self):
        self.records = self.stack_pins = self.connector_pins = self.headlines = 0
        self.skipped_pins: list[str] = []
        self.failures: list[str] = []
        self.unclassified: list[str] = []
        self.merged: list[str] = []


def inline(value) -> str:
    return yaml.safe_dump(value, default_flow_style=True, width=10**6, allow_unicode=True).strip().removesuffix("...").strip()


def split_name(name: str) -> tuple[str, str]:
    for vendor in VENDORS:
        if name.startswith(vendor + " "):
            return vendor, name[len(vendor) + 1:]
    head, _, tail = name.partition(" ")
    return head, tail or head


def part_id(name: str) -> str:
    vendor, model = split_name(name)
    return f"{slugify(vendor)}.{slugify(model)}"[:80].rstrip("-.")


def category_of(rec: dict, stats: Stats) -> tuple[str, str | None]:
    name = rec["part"]
    word = rec.get("category")
    if word in CATEGORY_WORDS:
        return CATEGORY_WORDS[word], None
    for pattern, category in CATEGORY_RULES:
        if re.search(pattern, name):
            return category, None
    stats.unclassified.append(name)
    return "custom", "Category not assigned by the importer; set it by hand."


def confidence_of(rec: dict) -> str:
    status = str(rec.get("status", "")).lower()
    return "second_hand" if ("second" in status or "stored" in status) else "extracted"


def source_of(rec: dict) -> dict:
    src = rec.get("source") or {}
    out = {"title": str(src.get("title", rec["part"]))}
    rev = " ".join(str(src[k]) for k in ("rev", "date") if src.get(k))
    if rev:
        out["rev"] = rev
    if src.get("url"):
        out["url"] = str(src["url"])
    if src.get("section"):
        out["page"] = str(src["section"])
    if src.get("note"):
        out["note"] = str(src["note"])
    return out


def pin_entry(spec, stats: Stats, where: str) -> dict | None:
    """Turn one research pin entry (mapping or bare signal name) into a PinAssignment mapping."""
    if not isinstance(spec, dict):
        spec = {"signal": spec}
    name = spec.get("signal")
    if name is None or str(name).strip().lower() in ("unconfirmed", "n/s", ""):
        stats.skipped_pins.append(f"{where}: no signal name")
        return None
    name = str(name)
    entry: dict = {"function": str(guess_function(name, spec.get("note"))), "vendor_name": name}
    direction = parse_direction(spec.get("dir"))
    if str(direction) != "unknown":
        entry["direction"] = str(direction)
    level = spec.get("level")
    if level is not None and str(level) != "n/s":
        entry["level"] = str(level)
        rng = parse_voltage_range(level)
        if rng and function_kind(guess_function(name, spec.get("note"))) == "power":
            entry["voltage"] = {"min": rng[0], "max": rng[1], "unit": "V"}
    if isinstance(spec.get("limit_A"), (int, float)):
        entry["current_limit"] = {"value": spec["limit_A"], "unit": "A"}
    fitting = parse_fitting(spec.get("option"))
    if str(fitting) != "unknown":
        entry["fitting"] = str(fitting)
    extras = {k: v for k, v in spec.items() if k not in ("signal", "dir", "level", "limit_A", "note") and not (k == "option" and str(fitting) != "unknown")}
    remarks = [str(spec["note"])] if spec.get("note") else []
    remarks += [f"{k}: {inline(v)}" for k, v in extras.items()]
    if remarks:
        entry["note"] = "; ".join(remarks)
    return entry


def pin_table(pins, stats: Stats, where: str, stack: bool) -> tuple[dict, list[str]]:
    """Expand a research pin table. Ranges are applied first, single pins after, so a single pin overrides its range."""
    table: dict = {}
    remarks: list[str] = []
    if not isinstance(pins, dict):
        if pins is not None:
            remarks.append(f"{where} pins: {inline(pins)}")
        return table, remarks
    ordered = sorted(pins.items(), key=lambda kv: len(expand_pin_key(kv[0])) == 1)
    for key, spec in ordered:
        names = expand_pin_key(key)
        signal = spec.get("signal") if isinstance(spec, dict) else spec
        signals = expand_signal_name(signal, len(names)) if signal is not None else [None] * len(names)
        for pin, sig in zip(names, signals):
            if stack and not re.fullmatch(r"H[12]-([1-9]|[1-4]\d|5[0-2])", pin):
                remarks.append(f"{where} {pin}: {inline(spec)}")  # an option remark filed among the pins
                continue
            one = dict(spec, signal=sig) if isinstance(spec, dict) else sig
            entry = pin_entry(one, stats, f"{where} {pin}")
            if entry:
                table[pin] = entry
    return table, remarks


def build(rec: dict, stats: Stats) -> dict:
    name = rec["part"]
    vendor, model = split_name(name)
    category, cat_note = category_of(rec, stats)
    notes: list[str] = [f"Imported from research note; status recorded there: {rec.get('status', 'confirmed fields only')}."]
    if cat_note:
        notes.append(cat_note)
    used = {"part", "category", "status", "source"}
    out: dict = {
        "schema": "gencube.part/1",
        "id": part_id(name),
        "identity": {"vendor": vendor, "model": model},
        "category": category,
        "provenance": {"source": source_of(rec), "confidence": confidence_of(rec)},
    }
    if (rec.get("source") or {}).get("url"):
        out["identity"]["url"] = str(rec["source"]["url"])

    # stack connector
    sc = rec.get("stack_connector")
    used.add("stack_connector")
    stack: dict = {"type": "unknown"}
    if isinstance(sc, dict):
        kind = str(sc.get("type", ""))
        stack["type"] = "PC104-H1H2" if kind.startswith("PC104") else ("none" if kind.startswith("none") else ("unknown" if kind in ("", "unpublished") else "other"))
        if sc.get("part_number") and sc["part_number"] != "unconfirmed":
            stack["part_number"] = str(sc["part_number"])
        is_stack = stack["type"] == "PC104-H1H2"
        table, remarks = pin_table(sc.get("pins"), stats, f"{name} stack", is_stack)
        if table and is_stack:
            stack["pins"] = table
        elif table:  # a board-to-board connector that is not the PC/104 stack
            rec = dict(rec, other_connectors=[{"ref": "main", "type": kind, "function": "board-to-board connector", "_table": table}, *(rec.get("other_connectors") or [])])
        notes += remarks
        notes += [f"stack_connector.{k}: {inline(v)}" for k, v in sc.items() if k not in ("pins", "part_number") and not (k == "type" and stack["type"] != "other")]
    elif "connectors" in rec or sc is None and "stack_connector" not in rec:
        stack["type"] = "unknown"
    out["stack"] = stack

    # other connectors (three dialects: other_connectors with ref or name, connectors with name)
    connectors: dict = {}
    for key in ("other_connectors", "connectors"):
        used.add(key)
        for item in rec.get(key) or []:
            ref = str(item.get("ref") or item.get("name") or f"X{len(connectors) + 1}")
            conn: dict = {}
            if item.get("function") or item.get("use"):
                conn["function"] = str(item.get("function") or item.get("use"))
            if item.get("type"):
                conn["type"] = str(item["type"])
            if item.get("part"):
                conn["part_number"] = str(item["part"])
            if item.get("mate"):
                conn["mate"] = str(item["mate"])
            table, remarks = (item["_table"], []) if "_table" in item else pin_table(item.get("pins"), stats, f"{name} {ref}", False)
            if table:
                conn["pins"] = table
            extra = [f"{k}: {inline(v)}" for k, v in item.items() if k not in ("ref", "name", "function", "use", "type", "part", "mate", "pins", "_table")]
            if remarks or extra or item.get("note"):
                conn["note"] = "; ".join(extra + [r.split(" pins: ", 1)[-1] for r in remarks])
            connectors[ref] = conn
    if connectors:
        out["connectors"] = connectors

    # power
    supplies, outputs, leftovers = [], [], []
    used.update({"supplies", "outputs", "supply"})
    for item in rec.get("supplies") or []:
        label = str(item.get("name") or item.get("rail") or "supply")
        entry: dict = {"name": label}
        rng = parse_voltage_range(item.get("range_V") if "range_V" in item else item.get("range"))
        if rng:
            entry["voltage"] = {"min": rng[0], "max": rng[1], "unit": "V"}
        limit = item.get("limit_A")
        if isinstance(limit, (int, float)):
            entry["current_limit" if item.get("out") else "current_max"] = {"value": limit, "unit": "A"}
        elif isinstance(item.get("trip_mA"), (int, float)) and item.get("out"):
            entry["current_limit"] = {"value": item["trip_mA"] / 1000, "unit": "A"}
        rail = guess_function(label)
        if function_kind(rail) == "power" and str(rail) in ("P5V", "P3V3", "VBAT"):
            entry["rail"] = str(rail)
        rest = {k: v for k, v in item.items() if k not in ("name", "rail", "in", "out") and not (k in ("range", "range_V") and rng) and not (k == "limit_A" and isinstance(limit, (int, float))) and not (k == "trip_mA" and "current_limit" in entry)}
        if rest:
            leftovers.append(f"supply {label}: {inline(rest)}")
        (outputs if item.get("out") else supplies).append(entry)
    for item in rec.get("outputs") or []:
        label = str(item.get("name", "output"))
        outputs.append({"name": label})
        rest = {k: v for k, v in item.items() if k != "name"}
        if rest:
            leftovers.append(f"output {label}: {inline(rest)}")
    one = rec.get("supply")
    if isinstance(one, dict):
        entry = {"name": "supply"}
        if isinstance(one.get("v_min"), (int, float)) and isinstance(one.get("v_max"), (int, float)):
            entry["voltage"] = {"min": one["v_min"], "max": one["v_max"], "unit": "V"}
        supplies.append(entry)
        loads = {}
        for key, mode in (("p_nom_w", "nominal"), ("p_max_w", "peak"), ("p_peak_w", "peak"), ("p_idle_w", "idle"), ("p_standby_w", "standby")):
            if isinstance(one.get(key), (int, float)):
                loads[mode] = {"value": one[key], "unit": "W"}
        rest = {k: v for k, v in one.items() if k not in ("v_min", "v_max", "p_nom_w", "p_max_w", "p_peak_w", "p_idle_w", "p_standby_w") or not isinstance(v, (int, float))}
        if rest:
            leftovers.append(f"supply: {inline(rest)}")
        if loads:
            out.setdefault("power", {})["loads"] = loads
    if supplies:
        out.setdefault("power", {})["supplies"] = supplies
    if outputs:
        out.setdefault("power", {})["outputs"] = outputs
    notes += leftovers

    # buses
    buses = []
    used.update({"buses", "data", "csp_address_default"})
    stack_functions = {p["function"] for p in stack.get("pins", {}).values()}
    for item in (rec.get("buses") or []) + (rec.get("data") or []):
        raw_type = str(item.get("type") or item.get("bus") or "other")
        bus: dict = {"type": BUS_TYPES.get(raw_type.strip().lower(), "other")}
        if bus["type"] == "i2c" and "I2C_A_SDA" in stack_functions or bus["type"] == "can" and "CAN_A_L" in stack_functions:
            bus["instance"], bus["connector"] = "A", "stack"
        address = item.get("address")
        if isinstance(address, int) and not isinstance(address, bool) and bus["type"] == "i2c":
            bus["address"] = address
        if item.get("protocol"):
            bus["protocol"] = str(item["protocol"])
        term = item.get("termination")
        if term is not None:
            bus["termination"] = "not_fitted" if str(term).lower() in ("none", "no", "false") else ("optional" if "option" in str(term).lower() or "jumper" in str(term).lower() else "fitted")
        pull = item.get("pullup", item.get("pullups"))
        if pull is not None:
            bus["pullups"] = "not_fitted" if str(pull).lower() in ("none", "external", "no", "false") else ("optional" if "option" in str(pull).lower() else "fitted")
        rest = {k: v for k, v in item.items() if k not in ("type", "bus", "protocol") and not (k == "address" and "address" in bus)}
        if rest or bus["type"] == "other":
            bus["note"] = inline({"type": raw_type, **rest} if bus["type"] == "other" else rest)
        buses.append(bus)
    csp = rec.get("csp_address_default")
    if csp is not None:
        target = next((b for b in buses if b["type"] == "can"), None)
        if target is not None and isinstance(csp, int):
            target["node_id"] = csp
            target.setdefault("protocol", "CSP")
        else:
            notes.append(f"csp_address_default: {inline(csp)}")
    if buses:
        out["buses"] = buses

    # mechanical, thermal, inhibits
    used.update({"mass_g", "size_mm", "temp_C", "temp_op_c", "inhibits", "mounting", "export", "note"})
    mech: dict = {}
    mass = rec.get("mass_g")
    if isinstance(mass, (int, float)):
        mech["mass"] = {"value": mass, "unit": "g"}
    elif mass is not None:
        notes.append(f"mass_g: {inline(mass)}")
    size = rec.get("size_mm")
    if isinstance(size, list) and len(size) == 3 and all(isinstance(x, (int, float)) for x in size):
        mech["size_mm"] = {"value": size, "unit": "mm"}
    elif size is not None:
        notes.append(f"size_mm: {inline(size)}")
    if stack["type"] == "PC104-H1H2":
        mech["hole_pattern"] = "pc104"
    if rec.get("mounting"):
        mech["mounting"] = str(rec["mounting"])
    if mech:
        out["mechanical"] = mech
    temp = rec.get("temp_C", rec.get("temp_op_c"))
    if isinstance(temp, list) and len(temp) == 2 and all(isinstance(x, (int, float)) for x in temp):
        out["thermal"] = {"operating": {"min": temp[0], "max": temp[1], "unit": "degC"}}
    elif temp is not None:
        notes.append(f"temperature: {inline(temp)}")
    inh = rec.get("inhibits")
    if isinstance(inh, dict):
        entries = []
        for key, kind in (("rbf", "rbf"), ("separation", "separation"), ("separation_switches", "separation"), ("scheme", "other")):
            if inh.get(key):
                entries.append({"kind": kind, "wiring": str(inh[key])})
        if entries:
            out["inhibits"] = entries
        rest = {k: v for k, v in inh.items() if k not in ("rbf", "separation", "separation_switches", "scheme")}
        if rest:
            notes.append(f"inhibits: {inline(rest)}")
    export_note = "Category named in the export ruling of the build brief; check the status before using the part in a reference design." if category in EXPORT_WATCH else None
    if rec.get("export") or export_note:
        out["export_control"] = {"status": "unknown", **({"basis": str(rec["export"])} if rec.get("export") else {}), **({"note": export_note} if export_note else {})}
    if rec.get("note"):
        notes.append(str(rec["note"]))
    notes += [f"{k}: {inline(v)}" for k, v in rec.items() if k not in used]

    # ports: a stack board has the stack slot; nothing else is guessed
    if stack.get("pins"):
        out["ports"] = {"stack": {"port_class": "P7", "connector": "stack"}}

    doc = out["provenance"]["source"]["title"]
    how = "vendor_request" if "stored" in str(rec.get("status", "")).lower() else "vendor_download"
    has_pins = bool(stack.get("pins")) or any(c.get("pins") for c in connectors.values())

    def group(present: bool, item: str) -> dict:
        if present:
            return {"status": "partial", "needs_upload": [{"item": "verify_pin_table" if item.endswith("pin_table") else item, "vendor_document": doc, "how_to_obtain": how}]}
        return {"status": "missing", "needs_upload": [{"item": item, "vendor_document": doc, "how_to_obtain": how}]}

    out["completeness"] = {
        "pins": group(has_pins, "stack_pin_table" if stack["type"] == "PC104-H1H2" else "connector_pin_tables"),
        "electrical_limits": group("power" in out, "electrical_limits"),
        "grounding": group(False, "grounding_scheme"),
        "command_set": group(False, "command_set"),
        "mechanical_drawing": group(False, "mechanical_drawing"),
        "thermal_limits": group("thermal" in out, "thermal_limits"),
        "inhibits": group("inhibits" in out, "inhibit_wiring"),
    }
    out["notes"] = notes
    return out


PUBLIC_KEYS = ("schema", "id", "identity", "category", "provenance")


def headline(record: dict) -> dict:
    """The public part of a record: identity, category, mass, size, source URL, and what is missing."""
    public = {k: record[k] for k in PUBLIC_KEYS}
    public["stack"] = {"type": record["stack"]["type"]}
    mech = {k: v for k, v in record.get("mechanical", {}).items() if k in ("mass", "size_mm", "hole_pattern")}
    if mech:
        public["mechanical"] = mech
    if "export_control" in record:
        public["export_control"] = record["export_control"]
    doc = record["provenance"]["source"]["title"]
    how = record["completeness"]["pins"]["needs_upload"][0]["how_to_obtain"]
    items = {"pins": "stack_pin_table" if record["stack"]["type"] == "PC104-H1H2" else "connector_pin_tables", "electrical_limits": "electrical_limits",
             "grounding": "grounding_scheme", "command_set": "command_set", "mechanical_drawing": "mechanical_drawing",
             "thermal_limits": "thermal_limits", "inhibits": "inhibit_wiring"}
    public["completeness"] = {g: {"status": "missing", "needs_upload": [{"item": item, "vendor_document": doc, "how_to_obtain": how}]} for g, item in items.items()}
    public["notes"] = ["Headline record of a commercial part. Pin tables, limits and commands come from the vendor document and belong in the private store."]
    return public


def overlay_of(record: dict, public: dict) -> dict:
    """What the private store adds to a public headline record."""
    overlay = {k: v for k, v in record.items() if k not in PUBLIC_KEYS and k != "export_control"}
    overlay["mechanical"] = {k: v for k, v in record.get("mechanical", {}).items() if k not in public.get("mechanical", {})}
    if not overlay["mechanical"]:
        del overlay["mechanical"]
    return overlay


def read_records(research: Path, stats: Stats) -> list[dict]:
    records = []
    for note in NOTES:
        path = research / note
        text = path.read_text(encoding="utf-8")
        for i, block in enumerate(re.findall(r"```yaml\n(.*?)```", text, re.S), 1):
            try:
                data = yaml.safe_load(block)
            except yaml.YAMLError as exc:
                stats.failures.append(f"{note} block {i}: YAML error: {str(exc).splitlines()[0]}")
                continue
            for rec in data if isinstance(data, list) else []:
                if isinstance(rec, dict) and rec.get("part"):
                    records.append(dict(rec, _note=note))
                else:
                    stats.failures.append(f"{note} block {i}: entry without a part name")
    return records


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("research", type=Path)
    ap.add_argument("--private", help="private store (default: GENCUBE_PRIVATE or ~/.gencube/private)")
    ap.add_argument("--matrix", type=Path, help="pin matrix CSV; its columns name the parts that get a public headline record")
    ap.add_argument("--headlines", action="store_true", help="write public headline records for the matrix parts")
    ap.add_argument("--all-parts", action="store_true", help="with --headlines: write a public headline record for every imported part")
    args = ap.parse_args(argv)

    stats = Stats()
    cat = Catalogue(private=args.private)
    matrix_ids = set()
    if args.matrix:
        with open(args.matrix, encoding="utf-8") as fh:
            matrix_ids = {part_id(name) for name in next(csv.reader(fh))[3:]}

    built: dict[str, dict] = {}
    for rec in read_records(args.research, stats):
        note = rec.pop("_note")
        try:
            record = build(rec, stats)
        except Exception as exc:  # a malformed entry must not stop the import
            stats.failures.append(f"{note}: {rec.get('part')}: {type(exc).__name__}: {exc}")
            continue
        if record["id"] in built:
            # the same part described in two notes: the later note adds to the earlier one
            first = built[record["id"]]
            notes = first.get("notes", []) + [f"Also described in {note}: {record['provenance']['source']['title']}"] + record.get("notes", [])[1:]
            merged = deep_merge(first, {k: v for k, v in record.items() if k not in ("provenance", "identity", "category", "notes", "completeness", "stack") or (k == "stack" and record["stack"].get("pins"))})
            merged["notes"] = notes
            built[record["id"]] = merged
            stats.merged.append(record["id"])
        else:
            built[record["id"]] = record

    for rid, record in built.items():
        try:
            PartRecord.model_validate(record)
            if args.headlines and (args.all_parts or rid in matrix_ids):
                public = headline(record)
                cat.write_public("part", PartRecord.model_validate(public), header=(
                    "Headline record of a commercial part (public tier): maker, model, category, mass, size and source only.\n"
                    "Written by tools/import_research.py. Pin tables and limits are in the private store."))
                stats.headlines += 1
            pub_path = cat.public_path("part", rid)
            if pub_path.is_file():
                cat.write_private_overlay("part", rid, overlay_of(record, headline(record)), replace=True,
                                          header="PRIVATE overlay written by tools/import_research.py. Unverified until checked against the vendor document.")
            else:
                cat.write_private_overlay("part", rid, {k: v for k, v in record.items() if k not in ("schema", "id")}, replace=True,
                                          header="PRIVATE record written by tools/import_research.py. Unverified until checked against the vendor document.")
        except GencubeError as exc:
            stats.failures.append(f"{rid}: {exc}")
            continue
        except Exception as exc:
            stats.failures.append(f"{rid}: {type(exc).__name__}: {str(exc)[:300]}")
            continue
        stats.records += 1
        stats.stack_pins += len(record["stack"].get("pins", {}))
        stats.connector_pins += sum(len(c.get("pins", {})) for c in record.get("connectors", {}).values())

    print(f"private store: {cat.private.root}")
    print(f"records written: {stats.records} (parts described twice and merged: {len(stats.merged)})")
    print(f"pins imported: {stats.stack_pins + stats.connector_pins} ({stats.stack_pins} stack, {stats.connector_pins} on other connectors)")
    print(f"public headline records written: {stats.headlines}")
    print(f"category not assigned (recorded as custom): {len(stats.unclassified)}")
    for name in stats.unclassified:
        print(f"    {name}")
    print(f"pins skipped: {len(stats.skipped_pins)}")
    for line in stats.skipped_pins:
        print(f"    {line}")
    print(f"parse failures: {len(stats.failures)}")
    for line in stats.failures:
        print(f"    {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
