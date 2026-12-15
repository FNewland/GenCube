"""Importer: runs on a made-up note in a temporary private store. The real research note and store are not touched."""

from pathlib import Path

import yaml

from gencube.core import UnitProtocol
from gencube.fsw import ProtocolStore, validate_protocol
from gencube.fsw.importer import PLAN, extract_codes, import_research

REPO = Path(__file__).resolve().parents[2]

NOTE = """# made-up note in the layout of research note 09
| K | Made-up driver collection | Apache-2.0 (`LICENSE`) | 2020 | drivers | C |

| Unit | Transport | Framing | Addressing | Command model | Timing | Firmware | Docs | Open driver |
|---|---|---|---|---|---|---|---|---|
| ISISPACE AntS (made-up row) | I2C slave | Command byte | 0x71 / 0x72 (made up) | K: reset 0x1A, arm 0x2B, deploy antenna 1 to 4 0x31 to 0x34 (parameter = burn time), status 0x40 (16-bit), counts 0x50/0x51 | Watchdog kick | none | Made-up ICD | K `apis/made-up`: C |
| GomSpace NanoPower P31u (made-up row) | I2C slave | One command byte | configurable | 3 commands in K: PING 61, REBOOT 62, CONFIG cmd/get/set 71/72/73. Text after | none | U | Made-up manual | K `apis/made-up-eps` (Apache-2.0): C |
| GomSpace NanoPower BPX (made-up row) | CSP | structures | node 29 (made up) | Ports: HK 21, reset counters 22 | U | U | Manual | G: C-3p |
"""


def test_codes_are_parsed_from_prose():
    pairs, skipped = extract_codes("K: reset 0xAA 0xA5 (two bytes), no-op 0x02, get/set 0x81/0x82, deploy 1 to 4 0xA1 to 0xA4", "hex")
    got = dict(pairs)
    assert got["reset"] == [0xAA, 0xA5] and got["no_op"] == [0x02]
    assert got["get_set_1"] == [0x81] and got["get_set_2"] == [0x82]
    assert [got[f"deploy_to_{k}"] for k in (1, 2, 3, 4)] == [[0xA1], [0xA2], [0xA3], [0xA4]]
    pairs, _ = extract_codes("PING 61, REBOOT 62, config 71/72/73, power 1000", "decimal")
    assert dict(pairs) == {"ping": [61], "reboot": [62], "config_1": [71], "config_2": [72], "config_3": [73]}


def test_import_writes_private_records_only(tmp_path):
    note = tmp_path / "note.md"
    note.write_text(NOTE, encoding="utf-8")
    store = ProtocolStore(REPO, private=tmp_path / "private")
    before = sorted(p.name for p in (REPO / "data/protocols/units").iterdir())
    result = import_research(note, store)
    assert result["total_records"] == 3 and result["extracted"] == 2 and result["second_hand"] == 1
    assert len(result["rows_not_found"]) == len(PLAN) - 3
    ants = store.load("isispace.ants-deployable-antenna-system")
    assert store.tier(ants.id) == "private"
    assert ants.commands["arm"].code == [0x2B] and ants.commands["deploy_antenna_to_3"].code == [0x33]
    assert ants.transports["primary"].address.value == 0x71
    assert str(ants.provenance.confidence) == "extracted" and ants.provenance.source.licence == "Apache-2.0"
    assert "no source code was copied" in ants.provenance.source.note
    assert str(store.load("gomspace.nanopower-bpx").provenance.confidence) == "second_hand"
    assert ants.status.status == "partial" and ants.status.needs_upload
    assert validate_protocol(ants).ok               # schema-valid and incomplete: gaps are warnings
    raw = yaml.safe_load((tmp_path / "private/protocols/gomspace.nanopower-p31u.yaml").read_text())
    UnitProtocol.model_validate(raw)
    assert sorted(p.name for p in (REPO / "data/protocols/units").iterdir()) == before
    assert import_research(note, store, dry_run=True)["total_items"] == result["total_items"]
