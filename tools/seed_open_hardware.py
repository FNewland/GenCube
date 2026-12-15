#!/usr/bin/env python3
"""Seed the public catalogue with open-hardware designs.

Reads the YAML of Appendix A of the open-backbone research note (pin tables taken
from open repositories) and writes one public PartRecord per design into
catalogue/parts/. Only designs listed in DESIGNS are written: each has an open
licence recorded in the note.

    python tools/seed_open_hardware.py /path/to/08_open_backbones_standards.md
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gencube.core import Catalogue, PartRecord, write_yaml  # noqa: E402
from gencube.core.io import dump_model  # noqa: E402
from gencube.core.signals import expand_pin_key, guess_function  # noqa: E402
from gencube.core.store import assert_public  # noqa: E402

#: research key -> record facts. Licences are as recorded in the research note, section 2.
DESIGNS = {
    "librecube_board_spec_v1_1": dict(
        id="librecube.board-spec.v1-1", vendor="LibreCube", model="Board specification", revision="1.1", category="reference_backbone", stack=True,
        licence="Specification text: licence not stated on the page (project documents recorded as CC BY 4.0). Project hardware policy: CERN-OHL-W.",
        url="https://librecube.codeberg.page/docs/standards/board_specification/",
        summary={"en": "Reference pin allocation for PC/104-style boards: two CAN buses, UARTs, switched 5 V lines.", "fr": "Affectation de broches de référence pour cartes de type PC/104 : deux bus CAN, liaisons UART, lignes 5 V commutées."},
        notes=["Reference specification, not a purchasable board.", "Board pitch 16 mm. No I2C and no 3.3 V rail in the specification."],
    ),
    "observed_satnogs_comms_v0_3_x": dict(
        id="libre-space.satnogs-comms.v0-3", vendor="Libre Space Foundation", model="SatNOGS COMMS", revision="0.3", category="uhf_radio", stack=True,
        licence="CERN OHL v1.2", url="https://gitlab.com/librespacefoundation/satnogs-comms/satnogs-comms-hardware",
        summary={"en": "UHF and S-band transceiver board on the LibreCube PC/104 template.", "fr": "Carte émetteur-récepteur UHF et bande S sur le gabarit PC/104 de LibreCube."},
        notes=["Pin table read from the PCB netlist; which connector is H1 and which is H2 was inferred from net names."],
    ),
    "observed_acubesat_obc_adcs_board": dict(
        id="acubesat.obc-adcs.v2-5", vendor="AcubeSAT (SpaceDot)", model="OBC/ADCS board", revision="adcs-obc-v2.5", category="obc", stack=True,
        licence="CERN-OHL-P v2", url="https://gitlab.com/acubesat/obc/obc-pcb",
        summary={"en": "On-board computer and attitude control board.", "fr": "Carte ordinateur de bord et contrôle d'attitude."},
        notes=["Pin table read from the PCB netlist; which connector is H1 and which is H2 was inferred.", "The project README calls the board work in progress."],
    ),
    "observed_spacelab_obdh2": dict(
        id="spacelab.obdh2", vendor="SpaceLab UFSC", model="OBDH 2.0", revision=None, category="obc", stack=True,
        licence="Hardware CERN OHL v2; documents CC BY-SA 4.0", url="https://github.com/spacelab-ufsc/obdh2",
        summary={"en": "On-board data handling module.", "fr": "Module de gestion de bord."},
        notes=["Pin table read from the project documentation source; columns H1A/H1B were read as odd and even pins."],
    ),
    "oresat_backplane_v2": dict(
        id="oresat.backplane.v2", vendor="Portland State Aerospace Society", model="OreSat backplane", revision="2", category="reference_backbone", stack=False,
        licence="CERN-OHL-S v2 (backplane); CERN OHL v1.2 (proto card)", url="https://github.com/oresat/oresat-backplane",
        summary={"en": "Reference card-cage backplane: two CAN buses and one 2S battery bus per card.", "fr": "Fond de panier de référence pour cage à cartes : deux bus CAN et un bus batterie 2S par carte."},
        notes=["Reference profile, not PC/104.", "Signal descriptions are a reading of PCB net names."],
        overrides={"VBUS": "VBAT"},
    ),
    "birds_platform_backplane_icd_rev_f": dict(
        id="kyutech.birds-backplane.rev-f", vendor="Kyushu Institute of Technology", model="BIRDS platform backplane", revision="ICD Rev F", category="reference_backbone", stack=False,
        licence="MIT", url="https://github.com/BIRDSOpenSource/BIRDS-GeneralDocumentation",
        summary={"en": "Reference backplane with six 50-pin slots routed by a CPLD.", "fr": "Fond de panier de référence à six emplacements de 50 broches, routés par un CPLD."},
        notes=["Reference profile, not PC/104.", "Pin tables were text-extracted from the ICD PDF."],
    ),
    "bacbus_v4r2": dict(
        id="buildacubesat.bacbus.v4r2", vendor="Build a CubeSat", model="bacBus", revision="v4r2", category="reference_backbone", stack=False,
        licence="CERN-OHL-S 2.0", url="https://codeberg.org/buildacubesat-project/bac-hardware",
        summary={"en": "Reference card-edge bus (M.2 Key-M) with two CAN buses per bus.", "fr": "Bus de référence sur connecteur de bord de carte (M.2 Key-M), deux bus CAN par bus."},
        notes=["Reference profile, not PC/104.", "The project states the hardware is experimental and not flight-rated."],
    ),
}


def appendix(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    block = re.search(r"```yaml\n(.*?)```", text[text.index("## Appendix A"):], re.S).group(1)
    return yaml.safe_load(block)


def pin_entry(row: dict, overrides: dict) -> dict:
    name = str(row["signal"])
    function = overrides.get(name) or str(guess_function(name, row.get("note")))
    entry = {"function": function, "vendor_name": name}
    if row.get("note"):
        entry["note"] = str(row["note"])
    return entry


def build(key: str, src: dict, meta: dict) -> dict:
    confidence = "extracted" if "extracted" in str(src.get("status", "")) else "confirmed"
    record: dict = {
        "schema": "gencube.part/1",
        "id": meta["id"],
        "identity": {k: v for k, v in dict(vendor=meta["vendor"], model=meta["model"], revision=meta["revision"], url=meta["url"]).items() if v},
        "category": meta["category"],
        "summary": meta["summary"],
        "open_hardware": True,
        "licence": meta["licence"],
        "provenance": {
            "source": {"title": f"{meta['vendor']} {meta['model']}: open repository", "url": str(src["source"]).split(" ")[0], "licence": meta["licence"], "note": str(src["source"])},
            "confidence": confidence,
            "note": str(src.get("status")),
        },
    }
    overrides = meta.get("overrides", {})
    functions: set[str] = set()
    if meta["stack"]:
        pins = {}
        for header in ("H1", "H2"):
            for row in src["connectors"].get(header, []):
                pins[f"{header}-{row['pin']}"] = pin_entry(row, overrides)
        functions = {p["function"] for p in pins.values()}
        record["stack"] = {"type": "PC104-H1H2", "part_number": str(src.get("connector")), "pins": pins}
        record["ports"] = {"stack": {"port_class": "P7", "connector": "stack"}}
        record["mechanical"] = {"hole_pattern": "pc104"}
    else:
        record["stack"] = {"type": "none"}
        record["connectors"] = {}
        for name, rows in src["connectors"].items():
            pins = {}
            for row in rows:
                for pin in expand_pin_key(row["pin"]):
                    pins[pin] = pin_entry(row, overrides)
            record["connectors"][name] = {"type": str(src.get("connector")), "pins": pins}
            functions |= {p["function"] for p in pins.values()}
    buses = []
    for bus, instance, marker in (("i2c", "A", "I2C_A_SDA"), ("i2c", "B", "I2C_B_SDA"), ("can", "A", "CAN_A_L"), ("can", "B", "CAN_B_L")):
        if marker in functions:
            buses.append({"type": bus, "instance": instance, "connector": "stack" if meta["stack"] else None})
    if buses:
        record["buses"] = [{k: v for k, v in b.items() if v} for b in buses]
    if src.get("rail_limits"):
        meta = {**meta, "notes": [*meta["notes"], f"Rail limits as recorded: {src['rail_limits']}"]}
    doc = f"{meta['vendor']} {meta['model']} repository"
    missing = lambda item: {"status": "missing", "needs_upload": [{"item": item, "vendor_document": doc, "how_to_obtain": "open_repository"}]}  # noqa: E731
    record["completeness"] = {
        "pins": {"status": "complete" if confidence == "confirmed" else "partial",
                 "needs_upload": [] if confidence == "confirmed" else [{"item": "verify_pin_table", "vendor_document": doc, "how_to_obtain": "open_repository"}]},
        "electrical_limits": missing("electrical_limits"),
        "grounding": missing("grounding_scheme"),
        "command_set": missing("command_set"),
        "mechanical_drawing": missing("mechanical_drawing"),
        "thermal_limits": missing("thermal_limits"),
        "inhibits": missing("inhibit_wiring"),
    }
    record["notes"] = meta["notes"]
    return record


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    cat = Catalogue(use_private=False)
    data = appendix(Path(argv[1]))
    for key, meta in DESIGNS.items():
        record = build(key, data[key], meta)
        model = PartRecord.model_validate(record)
        assert_public(model)
        header = (
            f"{meta['vendor']} {meta['model']}: public record of an open-hardware design.\n"
            f"Design licence: {meta['licence']}\n"
            "Pin functions were assigned by tools/seed_open_hardware.py from the signal names; the name in the source is kept in vendor_name.\n"
            "This record (the data, not the design) is offered under CC BY 4.0."
        )
        path = cat.public_path("part", meta["id"])
        write_yaml(path, dump_model(model), header)
        pins = len(model.stack.pins) + sum(len(c.pins) for c in model.connectors.values())
        print(f"{meta['id']}: {pins} pins -> {path.relative_to(cat.root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
