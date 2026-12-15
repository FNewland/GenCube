"""Importer of the command sets described in GenCube research note 09 into private-tier UnitProtocol records.

The research note lies outside the repository. This module holds only an extraction plan (which
row of the note belongs to which unit, its class, family and bus: headline facts) and a text parser.
Command names and codes are read from the note at run time and written to the private store. No
vendor source code is read or copied: the note cites the open driver each value was read from, and
that citation, with its licence, becomes the source of the record.
"""

from __future__ import annotations

import re
from pathlib import Path

from gencube.core.part import slugify

from .records import ProtocolStore

#: row marker in the note, record id, unit class, family, bus, how numbers are written, what the codes are
PLAN = [
    {"row": "GomSpace NanoPower P31u", "id": "gomspace.nanopower-p31u", "unit_class": "eps", "family": "command_response", "bus": "i2c", "numbers": "decimal", "items": "commands"},
    {"row": "GomSpace NanoPower BPX", "id": "gomspace.nanopower-bpx", "unit_class": "battery", "family": "csp", "bus": "can", "numbers": "decimal", "items": "commands"},
    {"row": "ISISPACE iEPS / ICEPS2", "id": "isispace.iceps2-ieps-compact-eps", "unit_class": "eps", "family": "command_response", "bus": "i2c", "numbers": "hex", "items": "commands"},
    {"row": "Clyde Space 3G EPS", "id": "clyde-space.3g-eps-no-inhibits-25-02451-25-02452-01-02453", "unit_class": "eps", "family": "command_response", "bus": "i2c", "numbers": "hex", "items": "commands"},
    {"row": "EnduroSat EPS I", "id": "endurosat.eps-eps-i-family-2018-pc-104-generation", "unit_class": "eps", "family": "register_map", "bus": "i2c", "numbers": "decimal", "items": "telemetry"},
    {"row": "NanoAvionics EPS", "id": "nanoavionics.eps-m6p", "unit_class": "eps", "family": "csp", "bus": "can", "numbers": "decimal", "items": "commands"},
    {"row": "ISISPACE TRXVU", "id": "isispace.trxvu", "unit_class": "uhf_radio", "family": "command_response", "bus": "i2c", "numbers": "hex", "items": "commands", "groups": ["Transmitter", "Receiver", "Both"]},
    {"row": "ISISPACE AntS", "id": "isispace.ants-deployable-antenna-system", "unit_class": "antenna_release", "family": "command_response", "bus": "i2c", "numbers": "hex", "items": "commands"},
    {"row": "ISISPACE iMTQ", "id": "isispace.imtq-v2", "unit_class": "magnetorquer", "family": "command_response", "bus": "i2c", "numbers": "hex", "items": "commands"},
    {"row": "ISISPACE iOBC supervisor", "id": "isispace.iobc-supervisor", "unit_class": "obc", "family": "command_response", "bus": "spi", "numbers": "hex", "items": "commands"},
    {"row": "CPUT STX", "id": "cput.stx-clyde-space-aac-pulsar-stx-family", "unit_class": "sband_tx", "family": "register_map", "bus": "i2c", "numbers": "hex", "items": "telemetry"},
    {"row": "CubeSpace CubeADCS Gen 1", "id": "stellenbosch-cubespace.qb50-adcs", "unit_class": "adcs_integrated", "family": "command_response", "bus": "i2c", "numbers": "decimal", "items": "commands"},
    {"row": "CubeSpace CubeWheel (Gen 1)", "id": "cubespace.cubewheel-gen-1", "unit_class": "reaction_wheel", "family": "command_response", "bus": "i2c", "numbers": "decimal", "items": "commands"},
    {"row": "Rocket Lab (Sinclair) RW-0.003", "id": "rocket-lab-sinclair.rw-0-003-7-i2c", "unit_class": "reaction_wheel", "family": "binary_framed", "bus": "uart", "numbers": "hex", "items": "commands", "framing": "slip_crc16_ccitt"},
    {"row": "Rocket Lab ST-16RT2", "id": "rocket-lab-sinclair.st-16rt2-28-v-option", "unit_class": "star_tracker", "family": "binary_framed", "bus": "rs485", "numbers": "hex", "items": "commands", "framing": "slip_crc16_ccitt", "source": "docs"},
    {"row": "arcsec Sagitta", "id": "arcsec.sagitta", "unit_class": "star_tracker", "family": "binary_framed", "bus": "uart", "numbers": "hex", "items": "commands", "framing": "custom"},
    {"row": "SolarMEMS nanoSSOC-D60", "id": "solarmems.nanossoc-d60", "unit_class": "sun_sensor", "family": "command_response", "bus": "i2c", "numbers": "hex", "items": "commands"},
    {"row": "GomSpace NanoCom AX100", "id": "gomspace.nanocom-ax100", "unit_class": "uhf_radio", "family": "csp", "bus": "can", "numbers": "decimal", "items": "commands"},
    {"row": "NovAtel OEM6 / OEM7", "id": "novatel.oem719", "unit_class": "gnss", "family": "binary_framed", "bus": "uart", "numbers": "hex", "items": "telemetry", "framing": "sync_len_crc32", "column": 3},
]

_HEX = r"0x[0-9A-Fa-f]{1,4}"
_STATUS = re.compile(r"\b(C-3p|C)\b")
_LICENCE = re.compile(r"\((Apache-2\.0|MIT|MPL-2\.0|GPL-3\.0|GPL header|GPL|NOSA|NASA Open Source Agreement 1\.3)[^)]*\)")


def letter_licence(text: str, driver_cell: str) -> str | None:
    """Licence of the open source a driver cell names by its letter (section 2 of the note)."""
    m = re.match(r"^([A-Z])\b", driver_cell.strip())
    if not m:
        return None
    for line in text.splitlines():
        if line.startswith(f"| {m.group(1)} |"):
            cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
            return re.sub(r"\s*\(.*$", "", cells[2])[:60] if len(cells) > 2 else None
    return None


def find_row(text: str, marker: str) -> list[str] | None:
    for line in text.splitlines():
        if line.startswith("| " + marker):
            return [c.strip() for c in line.strip().strip("|").split(" | ")]
    return None


def _name(raw: str) -> str:
    raw = re.sub(r"\([^)]*\)", " ", raw)
    raw = re.sub(r"^(K|A|Y|I|H|G|E) (commands|uses|driver uses|driver|defines)\b", " ", raw.strip())
    raw = re.sub(r"\b(and|then|with|plus|the|a|an|read|commands?|in|of|by|to)\b\s*$", " ", raw.strip())
    words = re.findall(r"[A-Za-z][A-Za-z0-9\.]*", raw)[-5:]
    return slugify(" ".join(words)).replace("-", "_").replace(".", "_")


def extract_codes(cell: str, numbers: str, groups: list[str] | None = None) -> tuple[list[tuple[str, list[int]]], int]:
    """(name, code bytes) pairs found in a command-model cell, and the count of code-like tokens that could not be named."""
    found: list[tuple[str, list[int]]] = []
    skipped = 0
    group = ""
    for sentence in re.split(r"(?<=[a-z0-9\)])\.\s+", cell):
        for g in groups or []:
            if sentence.strip().startswith(g + ":"):
                group = slugify(g).replace("-", "_") + "_"
        for chunk in re.split(r"[,;:]", sentence):
            chunk = chunk.strip()
            if numbers == "hex":
                m = re.match(rf"^(.*?)\s*({_HEX}(?:\s+{_HEX})*)((?:\s*(?:/|and|,)\s*{_HEX})*)(?:\s+to\s+({_HEX}))?(?:\s*\(.*)?$", chunk)
                if not m:
                    skipped += len(re.findall(_HEX, chunk))
                    continue
                name = _name(m.group(1))
                first = [int(x, 16) for x in re.findall(_HEX, m.group(2))]
                more = [int(x, 16) for x in re.findall(_HEX, m.group(3) or "")]
                if not name:
                    skipped += 1 + len(more)
                    continue
                if m.group(4):
                    for k, code in enumerate(range(first[-1], int(m.group(4), 16) + 1), start=1):
                        found.append((f"{group}{name}_{k}", first[:-1] + [code]))
                elif more:
                    found.append((f"{group}{name}_1", first))
                    found += [(f"{group}{name}_{k}", [c]) for k, c in enumerate(more, start=2)]
                else:
                    found.append((f"{group}{name}", first))
            else:
                m = re.match(r"^(.*?[A-Za-z\)])\s+(\d{1,3}(?:\s*/\s*\d{1,3})*)(?:\s+to\s+(\d{1,3}))?(?:\s*\(.*)?$", chunk)
                if not m or re.search(_HEX, chunk):
                    continue
                name = _name(m.group(1))
                codes = [int(x) for x in re.findall(r"\d+", m.group(2))]
                if not name or any(c > 255 for c in codes):
                    skipped += 1
                    continue
                if m.group(3) and int(m.group(3)) <= 255:
                    codes = list(range(codes[0], int(m.group(3)) + 1))
                if len(codes) == 1:
                    found.append((f"{group}{name}", codes))
                else:
                    found += [(f"{group}{name}_{k}", [c]) for k, c in enumerate(codes, start=1)]
    unique: dict[str, list[int]] = {}
    for name, code in found:
        key, k = name, 2
        while key in unique and unique[key] != code:
            key, k = f"{name}_{k}", k + 1
        unique[key] = code
    return [(n, c) for n, c in unique.items() if all(0 <= b <= 255 for b in c)], skipped


def build_record(plan: dict, cells: list[str], note_name: str, note_text: str = "") -> tuple[dict, dict] | None:
    column = plan.get("column", 4)
    if len(cells) <= column:
        return None
    cell = cells[column]
    driver = cells[-1]
    docs = cells[-2] if len(cells) > 2 else ""
    pairs, skipped = extract_codes(cell, plan["numbers"], plan.get("groups"))
    if not pairs:
        return None
    from_docs = plan.get("source") == "docs"
    status = _STATUS.findall(docs if from_docs else driver)
    confidence = "second_hand" if "C-3p" in status or not status else "extracted"
    lic = _LICENCE.search(driver)
    licence = lic.group(1) if lic else (None if from_docs else letter_licence(note_text, driver))
    record = {
        "schema": "gencube.protocol/1", "id": plan["id"], "unit_class": plan["unit_class"], "family": plan["family"],
        "summary": {"en": f"{plan['row']}: command names and codes as reported by GenCube research note 09. Argument and reply layouts are not filled in.",
                    "fr": f"{plan['row']} : noms et codes de commande tels que rapportés par la note de recherche GenCube 09. Les formats des arguments et des réponses ne sont pas renseignés."},
        "provenance": {"source": {"title": (f"Vendor document cited by GenCube research note 09: {docs[:200]}" if from_docs else f"Open driver cited by GenCube research note 09: {driver[:200]}"), "licence": licence,
                                  "note": f"Read from {note_name}, section 3, by text parsing. The note read the values in the cited driver; no source code was copied. Vendor documents keep their own terms."},
                       "confidence": confidence},
        "transports": {"primary": {"bus": plan["bus"]}},
        "framing": {"style": plan.get("framing", "csp" if plan["family"] == "csp" else "none")},
        "status": {"status": "partial", "needs_upload": [{"item": "argument and reply layouts, conversions, timing; check of every code", "vendor_document": docs[:160] or None, "how_to_obtain": "unknown"}]},
        "notes": ["Imported record: private tier. Check each code against the unit's interface document before use.",
                  f"Timing and housekeeping duties as the note states them: {cells[5][:300]}" if len(cells) > 6 and column == 4 else "Timing not stated in the note row."],
    }
    if record["framing"]["style"] == "custom":
        record["framing"]["hook"] = slugify(plan["id"]).replace("-", "_").replace(".", "_") + "_framing"
    if record["provenance"]["source"]["licence"] is None:
        del record["provenance"]["source"]["licence"]
    addr = re.search(r"0x[0-9A-Fa-f]{2}", cells[3]) if column == 4 and len(cells) > 3 else None
    if addr and plan["bus"] == "i2c":
        record["transports"]["primary"]["address"] = int(addr.group(0), 16)
    if plan["items"] == "telemetry":
        record["telemetry"] = {name: {"request": code} for name, code in pairs}
    else:
        record["commands"] = {name: {"code": code} for name, code in pairs}
    return record, {"id": plan["id"], "items": len(pairs), "kind": plan["items"], "unnamed_codes": skipped, "confidence": confidence, "licence": licence or ("vendor document" if from_docs else "not stated")}


def import_research(note_path: str | Path, store: ProtocolStore, dry_run: bool = False) -> dict:
    """Parse the note and write one private record per unit of the plan. Returns the counts."""
    path = Path(note_path)
    text = path.read_text(encoding="utf-8")
    written, not_found, empty = [], [], []
    for plan in PLAN:
        cells = find_row(text, plan["row"])
        if cells is None:
            not_found.append(plan["row"])
            continue
        built = build_record(plan, cells, path.name, text)
        if built is None:
            empty.append(plan["row"])
            continue
        record, info = built
        if not dry_run:
            info["path"] = str(store.write_private(record, "PRIVATE record written by python -m gencube.fsw import-research. Unverified until checked against the unit's interface document."))
        written.append(info)
    return {"records": written, "rows_not_found": not_found, "rows_without_codes": empty,
            "total_records": len(written), "total_items": sum(r["items"] for r in written),
            "extracted": sum(1 for r in written if r["confidence"] == "extracted"), "second_hand": sum(1 for r in written if r["confidence"] == "second_hand")}
