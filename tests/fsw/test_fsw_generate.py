"""Generators: XTCE, PUS table, F Prime components and topology, mission tree, C++ core against the reference, tier guard."""

import os
import shutil
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest
import yaml

from gencube.core import Catalogue
from gencube.fsw import ProtocolStore, load_spec
from gencube.fsw import cpp, fprime, xtce
from gencube.fsw.cli import main
from gencube.fsw.mission import generate_mission
from gencube.fsw.model import build_model
from gencube.fsw.pus import pus_rows
from gencube.fsw.records import FswError

REPO = Path(__file__).resolve().parents[2]
STORE = ProtocolStore(REPO, use_private=False)
SPEC = load_spec(REPO)
MISSION = REPO / "examples/fsw/mission_demo_3u.yaml"
BINDINGS = REPO / "examples/fsw/bindings_demo_3u.yaml"
FPRIME = Path(os.environ.get("FPRIME_ROOT", "/tmp/fprime"))
HAVE_FPP = shutil.which("fpp-check") is not None and (FPRIME / "Fw").is_dir()
X = "{http://www.omg.org/spec/XTCE/20180204}"


@pytest.fixture(scope="module")
def tree(tmp_path_factory):
    out = tmp_path_factory.mktemp("fsw_mission")
    cat = Catalogue(root=REPO, use_private=False)
    summary = generate_mission(MISSION, out, cat, bindings_path=BINDINGS)
    return out, summary


def test_mission_tree_has_every_table(tree):
    out, summary = tree
    for name in ("README.md", "units.yaml", "mode_table.yaml", "fdir_limits.yaml", "housekeeping.yaml", "dictionary.yaml", "pus_mapping.yaml",
                 "pus_mapping.md", "HOOKS.md", "report.yaml", "fprime/Top/units.fpp", "fprime/GenCube/Bus/Bus.fpp", "fprime/lib/gencube_dm/gencube_dm.cpp"):
        assert (out / name).is_file(), name
    assert summary["units_generated"] == 8 and not summary["units_without_record"]
    assert summary["compiled"] is False
    units = {u["designator"]: u for u in yaml.safe_load((out / "units.yaml").read_text())["units"]}
    assert units["eps"]["address"] == 0x2A and units["eps"]["address_source"] == "bindings" and units["eps"]["stand_in"] is True
    assert units["mtq"]["bus"] == "i2c" and units["gnss"]["bus"] == "uart" and units["gnss"]["address"] is None
    assert "obc" not in units and "tray" not in units           # no software for the computer itself or for mechanical parts
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "fiches synthétiques" in readme.lower() and "Avis" in readme   # the mission language is French


def test_mode_fdir_and_housekeeping_tables_invent_nothing(tree):
    out, _ = tree
    modes = yaml.safe_load((out / "mode_table.yaml").read_text())
    assert modes["initial_mode"] == "safe" and set(modes["modes"]) == {"safe", "imaging", "downlink"}
    assert all(state is None for state in modes["modes"]["safe"]["units"].values())   # the mission file gives no power for these units
    fdir = yaml.safe_load((out / "fdir_limits.yaml").read_text())
    assert fdir["limits"] and all(row["low"] is None and row["high"] is None and row["action"] is None for row in fdir["limits"])
    hk = yaml.safe_load((out / "housekeeping.yaml").read_text())
    eps = next(s for s in hk["structures"] if s["unit"] == "eps" and s["item"] == "hk")
    assert eps["structure_id"] == 1 * 256 + 2 and eps["period_s"] == 10
    assert eps["size_bytes"] == 40 and len(eps["parameters"]) == 20
    assert eps["parameters"][0] == {"name": "HkBatteryVoltage", "parameter_id": 4096 + 2, "type": "u16", "bits": 16, "unit": "V", "class_field": "battery_voltage", "calibration": [0.0, 0.001]}


def test_pus_table_follows_the_documented_rule(tree):
    out, _ = tree
    rows = yaml.safe_load((out / "pus_mapping.yaml").read_text())["rows"]
    pick = lambda **kw: [r for r in rows if all(r[k] == v for k, v in kw.items())]
    assert pick(unit="eps", item="set_output", direction="TC")[0] | {} == {**pick(unit="eps", item="set_output")[0], "service": 8, "subservice": 1, "identifier_value": 256 + 3}
    assert {(r["service"], r["subservice"]) for r in pick(unit="eps", item="hk", kind="housekeeping")} == {(3, 25), (3, 5), (3, 6), (3, 27)}
    assert {(r["service"], r["subservice"]) for r in pick(unit="radio", item="set_tx_bitrate")} == {(8, 1), (20, 3)}
    assert {(r["service"], r["subservice"]) for r in pick(unit="eps", kind="raw")} == {(2, 7), (2, 8), (2, 9)}
    assert pick(unit="eps", kind="query", class_op="get_status")[0]["subservice"] == 27
    assert pick(unit="ants", item="deploy_armed")[0]["kind"] == "pattern"
    text = (out / "pus_mapping.md").read_text(encoding="utf-8")
    assert "ECSS-E-ST-70-41C" in text and "TC[8,1]" in text and "unit_number * 256 + command_number" in text
    assert SPEC.pus["provenance"]["confidence"] == "assumed"


def test_xtce_structure(tree):
    out, _ = tree
    root = ET.parse(out / "xtce" / "example-fsw-3u.xtce.xml").getroot()
    assert root.tag == X + "SpaceSystem"
    systems = {s.get("name"): s for s in root.findall(X + "SpaceSystem")}
    assert set(systems) == {"Eps", "Radio", "Mtq", "Ants", "Mag", "Gnss", "Css", "Cam"}
    eps = systems["Eps"]
    params = {p.get("name") for p in eps.iter(X + "Parameter")}
    assert {"HkBatteryVoltage", "HkSolarCurrent2", "StatusStatusWord"} <= params
    cal = eps.find(f".//{X}FloatParameterType[@name='HkBatteryVoltage_t']/{X}IntegerDataEncoding/{X}DefaultCalibrator/{X}PolynomialCalibrator")
    assert [float(term.get("coefficient")) for term in cal] == [0.0, 0.001]
    hk = eps.find(f".//{X}SequenceContainer[@name='HkReport']")
    assert len(hk.find(X + "EntryList")) == 20
    assert hk.find(f".//{X}Comparison").get("value") == str(256 + 2)
    cmd = eps.find(f".//{X}MetaCommand[@name='SetOutput']")
    assert [a.get("name") for a in cmd.iter(X + "Argument")] == ["channel", "on"]
    assert cmd.find(f".//{X}FixedValueEntry").get("binaryValue") == "0103"
    refs = {e.get("parameterRef") for e in root.iter(X + "ParameterRefEntry")}
    names = {p.get("name") for p in root.iter(X + "Parameter")}
    assert refs <= names


def test_xtce_validates_against_the_schema(tree):
    out, _ = tree
    pytest.importorskip("lxml")
    if xtce.find_schema() is None:
        pytest.skip("XTCE 1.2 schema not on this machine (set GENCUBE_XTCE_XSD); structure is tested above")
    assert xtce.validate_xtce(out / "xtce" / "example-fsw-3u.xtce.xml") == []
    units = [(rid.split(".", 1)[1], n, build_model(STORE.load(rid)), []) for n, rid in enumerate(STORE.public_ids(), 1)]
    path = xtce.write_xtce(xtce.build_xtce("all-records", units), out / "all.xtce.xml")
    assert xtce.validate_xtce(path) == []
    bad = out / "bad.xml"
    bad.write_text(path.read_text().replace("parameterTypeRef=", "parameterTypeRefX=", 1))
    assert xtce.validate_xtce(bad)


def test_fpp_text_of_a_component(tree):
    out, _ = tree
    text = (out / "fprime/Components/SyntheticCmdEpsManager/SyntheticCmdEpsManager.fpp").read_text(encoding="utf-8")
    assert "passive component SyntheticCmdEpsManager" in text and "output port busWriteRead: Drv.I2cWriteRead" in text
    assert "sync command SET_OUTPUT(" in text and "$on: U8" in text and "opcode 3" in text
    assert 'telemetry HkBatteryVoltage: F32 id 1 format "{.6g} V"' in text
    cppfile = (out / "fprime/Components/SyntheticCmdEpsManager/SyntheticCmdEpsManager.cpp").read_text(encoding="utf-8")
    assert "HAND-WRITTEN" in cppfile and "m_core.tick" in cppfile
    hooks = (out / "HOOKS.md").read_text(encoding="utf-8")
    assert "geodetic_to_ecef" in hooks and "image_block_transfer" in hooks and "sun_angles_from_quadrants" in hooks
    top = (out / "fprime/Top/units.fpp").read_text(encoding="utf-8")
    assert "eps.configure(42);" in top and "eps.busWriteRead -> busI2cA.writeRead" in top and "radio.packetWriteRead -> busCanA.packetWriteRead" in top


@pytest.mark.skipif(not HAVE_FPP, reason="fpp-check or an F Prime checkout (FPRIME_ROOT) is not available")
def test_generated_fpp_passes_fpp_check(tree, tmp_path):
    out, _ = tree
    files = sorted((out / "fprime/Components").rglob("*.fpp")) + [out / "fprime/Top/units.fpp"]
    code, text = fprime.fpp_check(files, FPRIME, out / "fprime/GenCube")
    assert code == 0, text
    extra = []
    for rid in STORE.public_ids():          # every public record, not only those of the example mission
        info = fprime.write_component(build_model(STORE.load(rid)), tmp_path)
        extra.append(info["folder"] / f"{info['component']}.fpp")
    code, text = fprime.fpp_check(extra, FPRIME, REPO / "fsw/GenCube")
    assert code == 0, text
    broken = tmp_path / "broken.fpp"
    broken.write_text(extra[0].read_text().replace("sync input port run: Svc.Sched", "sync input port run: Svc.NoSuchPort"))
    assert fprime.fpp_check([broken], FPRIME, REPO / "fsw/GenCube")[0] != 0


@pytest.mark.skipif(not HAVE_FPP or shutil.which("fpp-to-cpp") is None, reason="fpp-to-cpp or an F Prime checkout is not available")
def test_skeleton_handlers_match_the_autocoder(tree, tmp_path):
    out, _ = tree
    for folder in sorted((out / "fprime/Components").iterdir()):
        assert fprime.handler_mismatches(folder, FPRIME, out / "fprime/GenCube", tmp_path / "ac") == []


@pytest.mark.skipif(shutil.which("g++") is None, reason="no C++ compiler")
def test_cpp_core_agrees_with_the_reference(tmp_path):
    result = cpp.golden_test([STORE.load(rid) for rid in STORE.public_ids()], tmp_path)
    assert set(result["skipped"]) == {"synthetic.canopen-propulsion"}
    assert result["requests"] > 90 and result["replies"] > 30 and result["transcripts"] > 40
    code, text = cpp.build_and_run(result, REPO / "fsw/lib/gencube_dm")
    assert code == 0, text[-3000:]
    assert "0 failures" in text
    tables = tmp_path / "synthetic_cmd_eps_tables.cpp"       # a wrong table must be caught
    tables.write_text(tables.read_text().replace("0x08}", "0x09}", 1))
    code, text = cpp.build_and_run(result, REPO / "fsw/lib/gencube_dm")
    assert code != 0 and "FAIL synthetic.cmd-eps" in text


def test_unit_without_a_record_is_listed_not_invented(tmp_path):
    cat = Catalogue(root=REPO, use_private=False)
    summary = generate_mission(REPO / "examples/mission_3u.yaml", tmp_path / "o", cat)
    missing = {m["designator"] for m in summary["units_without_record"]}
    assert {"eps", "mtq", "radio"} <= missing and summary["units_generated"] == 0 and summary["incomplete"] is True
    assert "incompl" in (tmp_path / "o/README.md").read_text(encoding="utf-8").lower()


def private_setup(tmp_path):
    priv = tmp_path / "private"
    record = yaml.safe_load((REPO / "data/protocols/units/synthetic.cmd-magnetorquer.yaml").read_text())
    record["id"] = "isispace.imtq-v2"                      # stands for a private record with the id of a catalogue part
    record["commands"]["secret_command"] = {"code": [0xEE]}
    (priv / "protocols").mkdir(parents=True)
    (priv / "protocols" / "isispace.imtq-v2.yaml").write_text(yaml.safe_dump(record, sort_keys=False))
    return priv


def test_private_record_is_used_by_part_id_and_refused_inside_the_repository(tmp_path):
    priv = private_setup(tmp_path)
    cat = Catalogue(root=REPO, private=priv)
    summary = generate_mission(REPO / "examples/mission_3u.yaml", tmp_path / "out", cat)
    assert summary["private_records_used"] is True and summary["units_generated"] == 1
    mtq = next(u for u in summary["units"] if u["designator"] == "mtq")
    assert mtq["tier"] == "private" and mtq["protocol"] == "isispace.imtq-v2" and mtq["address"] is not None
    assert "PRIVATE" in (tmp_path / "out/units.yaml").read_text() and "PRIVATE" in next((tmp_path / "out/simulators").glob("*.py")).read_text()
    inside = REPO / "fsw" / "generated" / "_test_private_refused"
    with pytest.raises(FswError) as err:
        generate_mission(REPO / "examples/mission_3u.yaml", inside, cat)
    assert not inside.exists() and "isispace.imtq-v2" in err.value.message("fr")
    assert main(["--private", str(priv), "unit", "isispace.imtq-v2", "-o", str(inside)]) == 2 and not inside.exists()
    repo_text = "".join(p.read_text(encoding="utf-8", errors="ignore") for p in (REPO / "data/protocols").rglob("*.yaml"))
    assert "secret_command" not in repo_text


def test_command_line(tmp_path, capsys):
    assert main(["--public-only", "validate", "synthetic.cmd-eps", "st.lis3mdl"]) == 0
    assert main(["--public-only", "--lang", "fr", "validate", "--strict", "ublox.ubx-nav-pvt"]) == 1
    assert "n'est pas rattaché" in capsys.readouterr().out
    assert main(["--public-only", "roundtrip", "synthetic.esc-adcs", str(REPO / "examples/fsw/new_unit_example.yaml")]) == 0
    assert main(["--public-only", "list"]) == 0 and main(["--public-only", "--lang", "fr", "classes"]) == 0
    assert "Propulsion (proposition)" in capsys.readouterr().out
    assert main(["--public-only", "simulator", "synthetic.cmd-eps", "-o", str(tmp_path / "sim")]) == 0
    assert main(["--public-only", "unit", "synthetic.cmd-eps", "-o", str(tmp_path / "unit")]) == 0
    assert "not compiled" in capsys.readouterr().out
    assert main(["--public-only", "mission", str(MISSION), "--bindings", str(BINDINGS), "-o", str(tmp_path / "m")]) == 0


def test_stand_in_records_leave_the_configuration_incomplete(tree):
    """A stand-in describes no real unit: the report lists it and never calls the configuration complete."""
    out, summary = tree
    assert summary["stand_ins"] and summary["incomplete"] is True and not summary["units_without_record"]
    report = yaml.safe_load((out / "report.yaml").read_text(encoding="utf-8"))
    assert report["incomplete"] is True and report["stand_ins"] == summary["stand_ins"]
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "incomplète" in readme and "Chaque équipement qui demande du logiciel" not in readme


def test_cli_language_comes_from_the_arguments_of_the_call(tmp_path, capsys):
    """--lang passed to main() sets the language of the tree; without it the mission's language (French here) is used."""
    from gencube.fsw.cli import main

    base = ["--root", str(REPO), "--public-only"]
    tail = ["mission", str(MISSION), "--bindings", str(BINDINGS)]
    assert main([*base, "--lang", "en", *tail, "-o", str(tmp_path / "en")]) == 0
    text = capsys.readouterr().out
    assert "stand-in" in text and "incomplete" in text
    assert yaml.safe_load((tmp_path / "en/report.yaml").read_text(encoding="utf-8"))["language"] == "en"
    assert "Synthetic stand-in records" in (tmp_path / "en/README.md").read_text(encoding="utf-8")
    assert main([*base, *tail, "-o", str(tmp_path / "fr")]) == 0
    assert yaml.safe_load((tmp_path / "fr/report.yaml").read_text(encoding="utf-8"))["language"] == "fr"
