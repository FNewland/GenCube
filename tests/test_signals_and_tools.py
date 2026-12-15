"""Signal-name heuristics and the two seed tools."""

import importlib.util
from pathlib import Path

import pytest

from gencube.core import Catalogue
from gencube.core.signals import expand_pin_key, expand_signal_name, guess_function, parse_direction, parse_fitting, parse_voltage_range
from gencube.core.vocab import Tier

from conftest import REPO


@pytest.mark.parametrize("name, expected", [
    ("I2C_SDA", "I2C_A_SDA"), ("I2C_B_SCL", "I2C_B_SCL"), ("CANL", "CAN_A_L"), ("CAN2+", "CAN_B_H"), ("CAN", "CAN_A_UNSPEC"),
    ("5V", "P5V"), ("+5V_USB", "P_OTHER"), ("5V_IN_CHARGE", "P_OTHER"), ("VCC_SYS", "P3V3"), ("3V3_IN", "P3V3"),
    ("VBATT", "VBAT"), ("VBAT_IN", "VBAT"), ("OUT-3", "SW_OUT"), ("ENA_PWR_3", "SW_EN"), ("PWR_3", "SW_OUT"),
    ("GND", "GND"), ("AGND", "AGND"), ("RBF_A", "INH_RBF"), ("DEP_SW_1", "INH_SEP"), ("-RESET", "RESET"),
    ("EPS_3V3_ADCS", "P_OTHER"), ("UART_1_RX", "UART_RX"), ("UART_C_TO_BUS", "UART_TX"), ("SPI_0_CS_1", "SPI_CS"),
    ("GPS_HEARTBEAT_PPS", "PPS"), ("USER4", "RESERVED"), ("NC", "NC"), ("RS422_TX_P", "RS4XX"), ("mystery", "OTHER"),
])
def test_guess_function(name, expected):
    assert str(guess_function(name)) == expected


def test_note_is_used_when_the_name_says_nothing():
    assert str(guess_function("S0", "RBF switch NC")) == "INH_RBF"
    assert str(guess_function("S1", "Separation switch NC")) == "INH_SEP"


def test_parsers():
    assert expand_pin_key("H1-1..H1-3") == ["H1-1", "H1-2", "H1-3"] and expand_pin_key("1-4") == ["1", "2", "3", "4"]
    assert expand_pin_key("H2-33..H2-34") == ["H2-33", "H2-34"] and expand_pin_key("black") == ["black"]
    assert expand_signal_name("IO.23..IO.0", 24)[:2] == ["IO.23", "IO.22"] and expand_signal_name("S0", 2) == ["S0", "S0"]
    assert parse_voltage_range("6.0-8.4 V") == [6.0, 8.4] and parse_voltage_range("6.0-8.4 V or 12.0-16.8 V") is None
    assert parse_voltage_range("5V") is None and parse_voltage_range([3, 3.6]) == [3.0, 3.6]
    assert str(parse_direction("out")) == "out" and str(parse_direction("n/s")) == "unknown"
    assert str(parse_fitting("optional")) == "optional" and str(parse_fitting(None)) == "unknown"


def _tool(name):
    spec = importlib.util.spec_from_file_location(name, REPO / "tools" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NOTE = '''# test note
```yaml
- part: ACME PowerBoard X1
  status: C-PDF
  source: {title: PowerBoard X1 Datasheet, rev: "3", url: "https://example.org/x1.pdf"}
  stack_connector:
    type: PC104-H1H2
    pins:
      H1-41: {signal: I2C_SDA, dir: bidir, option: default}
      H1-47..H1-48: {signal: "OUT-1..OUT-2", dir: out}
      H2-45: {signal: ACMESECRETNET, dir: out, level: "6.0-8.4 V"}
  other_connectors:
    - {ref: P1, function: debug, type: 4-pin, pins: {1-2: GND, 3: RXD, 4: TXD}}
  buses: [{type: I2C, address: 0x2B, pullup: 4k7}]
  mass_g: 91
  temp_C: [-40, 85]
  odd_field: kept as a note
- part: ACME Loose Unit
  status: C-STORED
  source: {title: Loose Unit ICD, rev: "1", url: "https://example.org/u.pdf"}
  stack_connector: {type: none}
```
'''


def test_import_research_keeps_pin_tables_private(sandbox, tmp_path, monkeypatch, capsys):
    research = tmp_path / "research"
    research.mkdir()
    tool = _tool("import_research")
    (research / tool.NOTES[0]).write_text(NOTE)
    for other in tool.NOTES[1:]:
        (research / other).write_text("nothing here\n")
    matrix = tmp_path / "matrix.csv"
    matrix.write_text("pin,status,boards_using,ACME PowerBoard X1\n")
    monkeypatch.setenv("GENCUBE_ROOT", str(sandbox.root))
    assert tool.main([str(research), "--private", str(sandbox.private_dir), "--matrix", str(matrix), "--headlines"]) == 0
    out = capsys.readouterr().out
    assert "records written: 2" in out and "pins imported: 8 (4 stack, 4 on other connectors)" in out and "parse failures: 0" in out
    assert "public headline records written: 1" in out

    # the repository got the headline only
    repo_text = sandbox.repo_files_text()
    assert "ACMESECRETNET" not in repo_text and "I2C_SDA" not in repo_text and "OUT-1" not in repo_text
    public = sandbox.cat(use_private=False)
    assert public.public_ids("part") == ["acme.powerboard-x1"]
    head = public.part("acme.powerboard-x1")
    assert head.stack.pins == {} and head.mechanical.mass.value == 91 and head.category == "custom"
    assert head.completeness.pins.status == "missing" and head.completeness.pins.needs_upload[0].vendor_document == "PowerBoard X1 Datasheet"

    # the private store holds the rest, with source and confidence
    cat = sandbox.cat()
    part = cat.part("acme.powerboard-x1")
    assert set(part.stack.pins) == {"H1-41", "H1-47", "H1-48", "H2-45"}
    assert part.stack.pins["H1-48"].vendor_name == "OUT-2" and part.stack.pins["H1-48"].function == "SW_OUT"
    pin = part.stack.pins["H2-45"]
    assert pin.tier == Tier.private and pin.vendor_name == "ACMESECRETNET" and pin.function == "OTHER"
    assert part.provenance.confidence == "extracted" and part.provenance.source.title == "PowerBoard X1 Datasheet"
    assert part.connectors["P1"].pins["2"].function == "GND" and part.connectors["P1"].pins["4"].function == "UART_TX"
    assert part.buses[0].address.value == 0x2B and part.buses[0].pullups == "fitted" and part.buses[0].instance == "A"
    assert part.thermal.operating.max == 85 and part.completeness.pins.status == "partial"
    assert any("odd_field" in n for n in part.notes)
    loose = cat.load("part", "acme.loose-unit")
    assert not loose.has_public and loose.model.provenance.confidence == "second_hand"


def test_seed_open_hardware_writes_public_records_with_licences(sandbox, tmp_path, monkeypatch, capsys):
    note = tmp_path / "08.md"
    tool = _tool("seed_open_hardware")
    blocks = []
    for key, meta in tool.DESIGNS.items():
        head = f'{key}:\n  source: "https://example.org/{key} (file)"\n  status: confirmed\n  connector: test\n  connectors:\n'
        if meta["stack"]:
            body = "    H1:\n      - {pin: 1, signal: CAN_A_L}\n    H2:\n      - {pin: 29, signal: GND}\n"
        else:
            body = "    main:\n      - {pin: '1-2', signal: VBUS}\n"
        blocks.append(head + body)
    entries = "".join(blocks)
    note.write_text(f"## Appendix A. Pin-outs as YAML\n\n```yaml\n{entries}```\n")
    monkeypatch.setenv("GENCUBE_ROOT", str(sandbox.root))
    assert tool.main(["seed", str(note)]) == 0
    cat = sandbox.cat(use_private=False)
    assert len(cat.public_ids("part")) == len(tool.DESIGNS)
    sat = cat.part("libre-space.satnogs-comms.v0-3")
    assert sat.open_hardware and sat.licence == "CERN OHL v1.2" and sat.stack.pins["H1-1"].function == "CAN_A_L"
    assert sat.completeness.pins.status == "complete" and sat.buses[0].type == "can"
    ore = cat.part("oresat.backplane.v2")
    assert ore.stack.type == "none" and ore.connectors["main"].pins["2"].function == "VBAT"
