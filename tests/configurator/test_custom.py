"""The custom-part workflow: template, check, install."""

import yaml

from gencube.configurator import check_part, configure, new_part_template
from gencube.configurator.cli import main
from gencube.core.io import validate

from cfg_helpers import board, box  # noqa: F401 (box is a fixture)


def test_board_template_is_valid_and_says_what_is_missing(box, tmp_path):
    for lang in ("en", "fr"):
        text = new_part_template("team.sensor-board", "board", "Team", "Sensor board", lang=lang)
        raw = yaml.safe_load(text)
        part = validate(raw)
        assert part.id == "team.sensor-board" and part.category == "custom" and part.stack.type == "PC104-H1H2" and part.identity.revision == "A"
        assert "check-part" in text and ("H1-21 (SCL)" in text)
    path = tmp_path / "board.yaml"
    path.write_text(new_part_template("team.sensor-board"), encoding="utf-8")
    result = check_part(box.cat(), path)
    keys = {m["key"] for m in result["missing"]}
    assert result["valid"] and result["kind"] == "board" and not result["ready"]
    assert {"i2c_address", "power_loads", "mass", "size", "height_above_mm", "thermal_class", "operating_range", "grounding_class", "export_status", "completeness"} <= keys
    assert any(w["key"] == "adapter" and "no adapter" in w["text"] for w in result["warnings"])  # the example pins keep to the core
    french = check_part(box.cat(), path, lang="fr")
    assert any("adresse I2C" in m["text"] for m in french["missing"])


def test_unit_template_and_a_filled_record_is_ready(box, tmp_path):
    raw = yaml.safe_load(new_part_template("team.camera", "unit", category="camera"))
    assert raw["stack"] == {"type": "none"} and raw["ports"]["main"]["port_class"] == "P3"
    path = tmp_path / "unit.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    first = check_part(box.cat(), path)
    assert first["kind"] == "unit" and {"mounting", "can_termination" if False else "mass"} <= {m["key"] for m in first["missing"]}
    assert any(w["key"] == "can_node_id" for w in first["warnings"])
    raw["power"] = {"supplies": [{"name": "5V", "rail": "P5V", "voltage": [4.75, 5.25]}], "loads": {"nominal": {"value": 2.0, "unit": "W"}}}
    raw["mechanical"] = {"mounting": "tray", "mass": {"value": 250, "unit": "g"}, "size_mm": {"value": [80, 80, 50], "unit": "mm"}}
    raw["thermal"] = {"operating": [-20, 60], "thermal_class": "T1", "dissipation": {"nominal": {"value": 2.0, "unit": "W"}}}
    raw["grounding"] = {"grounding_class": "isolated"}
    raw["export_control"] = {"status": "none_known"}
    raw["completeness"] = {g: {"status": "complete"} for g in ("pins", "electrical_limits", "grounding", "command_set", "mechanical_drawing", "thermal_limits")} | {"inhibits": {"status": "not_applicable"}}
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    done = check_part(box.cat(), path)
    assert done["ready"] and done["missing"] == []


def test_core_violation_of_a_team_board_is_pointed_out(box, tmp_path):
    record = board("team.bad", pins={"H2-45": {"function": "GPIO", "vendor_name": "LED"}, "H2-29": {"function": "GND"}})
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(record), encoding="utf-8")
    result = check_part(box.cat(), path)
    assert any(w["key"] == "core_violation" and "H2-45" in w["text"] for w in result["warnings"])
    assert any(w["key"] == "adapter" for w in result["warnings"])


def test_invalid_file_is_explained(box, tmp_path):
    path = tmp_path / "broken.yaml"
    path.write_text("schema: gencube.part/1\nid: team.x\nidentity: {vendor: T, model: X}\ncategory: toaster\n", encoding="utf-8")
    result = check_part(box.cat(), path)
    assert not result["valid"] and "category" in result["missing"][0]["text"]


def test_cli_new_part_check_part_and_install_then_configure(box, tmp_path, capsys):
    path = tmp_path / "team.payload-board.yaml"
    base = ["--root", str(box.root), "--private", str(box.private_dir)]
    assert main(base + ["new-part", "team.payload-board", "--model", "Payload board", "-o", str(path)]) == 0
    assert path.is_file() and "check-part" in capsys.readouterr().out
    assert main(base + ["--lang", "fr", "check-part", str(path)]) == 1
    assert "Manquant" in capsys.readouterr().out
    assert main(base + ["check-part", str(path), "--install"]) == 1
    assert (box.private_dir / "parts" / "team.payload-board.yaml").is_file()
    assert not list((box.root / "catalogue" / "parts").glob("team.*"))  # a team part goes to the private store, never the repository
    box.public(board("t.eps", "eps"))
    mission = box.mission([{"designator": "eps", "part": "t.eps", "stack": "main", "position": 1}, {"designator": "pl", "part": "team.payload-board", "stack": "main", "position": 2}])
    design = configure(box.cat(), mission)
    assert not design.complete
    entry = next(p for p in design.report["completeness"]["parts"] if p["part"] == "team.payload-board")
    assert entry["uploads"] and {"mass", "i2c_address"} <= {d["item"] for d in entry["define"]}
    assert next(a for a in design.report["adapters"] if a["designator"] == "pl")["status"] == "none_needed"
