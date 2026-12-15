"""Schema round-trips, JSON Schema export and model rules."""

import json

import jsonschema
import pytest
import yaml

from gencube.core import MODELS, DataError, PartRecord, Range, Value, dump_model, json_schema, load_file, read_yaml, validate
from gencube.core.io import to_yaml
from gencube.core.schemas import schema_filename
from gencube.core.vocab import PortClass, SignalFunction, function_class, function_kind

from conftest import REPO, board

def _core_file(path) -> bool:
    """True for a file of a core type. Other packages keep tables of their own types under data/ and test them themselves."""
    raw = read_yaml(path)
    return isinstance(raw, dict) and raw.get("schema") in MODELS


PUBLIC_FILES = sorted(
    p for p in [*REPO.glob("catalogue/*/*.yaml"), *REPO.glob("data/**/*.yaml"), *REPO.glob("examples/*.yaml")] if _core_file(p)
)


def test_public_files_exist():
    kinds = {read_yaml(p)["schema"] for p in PUBLIC_FILES}
    assert kinds == set(MODELS), "every schema has at least one file in the repository"


@pytest.mark.parametrize("path", PUBLIC_FILES, ids=lambda p: p.name)
def test_file_validates_and_round_trips(path):
    raw = read_yaml(path)
    model = validate(raw, str(path))
    again = validate(yaml.safe_load(to_yaml(dump_model(model))), "round trip")
    assert again == model


@pytest.mark.parametrize("path", PUBLIC_FILES, ids=lambda p: p.name)
def test_file_matches_exported_json_schema(path):
    raw = read_yaml(path)
    jsonschema.validate(json.loads(json.dumps(raw)), json_schema(raw["schema"]))


@pytest.mark.parametrize("key", sorted(MODELS))
def test_exported_schema_files_are_current(key):
    stored = json.loads((REPO / "schemas" / schema_filename(key)).read_text(encoding="utf-8"))
    assert stored == json_schema(key), "run: gencube schema export"


def test_every_file_needs_a_known_schema_key(tmp_path):
    path = tmp_path / "x.yaml"
    path.write_text("id: x\n")
    with pytest.raises(DataError) as err:
        load_file(path)
    assert err.value.key == "error.no_schema_key"
    path.write_text("schema: gencube.part/99\nid: x\n")
    with pytest.raises(DataError) as err:
        load_file(path)
    assert err.value.key == "error.unknown_schema"


def test_unknown_key_is_an_error():
    raw = board("a")
    raw["colour"] = "red"
    with pytest.raises(DataError) as err:
        validate(raw)
    assert "colour" in err.value.params["detail"]
    raw = board("a", pins={"H1-1": {"function": "CAN_A_L", "speed": 3}})
    with pytest.raises(DataError):
        validate(raw)


def test_duplicate_yaml_key_is_an_error(tmp_path):
    path = tmp_path / "dup.yaml"
    path.write_text("schema: gencube.part/1\nid: a\nid: b\n")
    with pytest.raises(DataError) as err:
        load_file(path)
    assert err.value.key == "error.yaml"


def test_value_forms():
    assert Value.model_validate(5).value == 5
    v = Value.model_validate({"value": 5, "unit": "g", "confidence": "confirmed", "source": {"title": "DS", "rev": "2", "page": 4}})
    assert v.unit == "g" and v.source.page == 4 and v.confidence == "confirmed"
    r = Range.model_validate([6.0, 8.4])
    assert (r.min, r.max) == (6.0, 8.4) and r.contains(Range(min=6.5, max=8.0)) is True
    assert Range(min=None, max=5).contains(r) is None


def test_bad_stack_pin_name_and_vocabulary():
    with pytest.raises(DataError):
        validate(board("a", pins={"H3-1": {"function": "GND"}}))
    with pytest.raises(DataError):
        validate(board("a", pins={"H1-1": {"function": "CANL"}}))
    with pytest.raises(DataError):
        validate(board("a", category="toaster"))


def test_port_must_name_a_defined_connector():
    with pytest.raises(DataError):
        validate(board("a", ports={"x": {"port_class": "P1", "connector": "J9"}}))
    ok = validate(board("a", connectors={"J9": {"type": "4-pin"}}, ports={"x": {"port_class": "P1", "connector": "J9"}}))
    assert isinstance(ok, PartRecord)


def test_port_class_table_matches_enum(public_cat):
    table = public_cat.port_classes()
    assert set(table.classes) == set(PortClass)
    for definition in table.classes.values():
        assert set(definition.name) == {"en", "fr"} and set(definition.definition) == {"en", "fr"}


def test_function_kinds():
    assert function_kind(SignalFunction.VBAT) == "power"
    assert function_kind(SignalFunction.AGND) == "ground"
    assert function_kind(SignalFunction.NC) == "none"
    assert function_kind(SignalFunction.GPIO) == "signal"
    assert function_class(SignalFunction.I2C_B_SDA) == function_class(SignalFunction.I2C_A_SDA)


def test_profiles_follow_the_owner_ruling(public_cat):
    a = public_cat.profile("GC-A")
    got = {pin: str(p.function) for pin, p in a.pins.items()}
    assert got == {
        "H1-41": "I2C_A_SDA", "H1-43": "I2C_A_SCL", "H1-23": "I2C_B_SDA", "H1-21": "I2C_B_SCL",
        "H1-1": "CAN_A_L", "H1-3": "CAN_A_H", "H2-25": "P5V", "H2-26": "P5V", "H2-27": "P3V3", "H2-28": "P3V3",
        "H2-29": "GND", "H2-30": "GND", "H2-31": "GND", "H2-32": "GND", "H2-45": "VBAT", "H2-46": "VBAT",
    }
    assert all(p.pass_through for p in a.pins.values())
    vbat = a.electrical.rails[SignalFunction.VBAT]
    assert (vbat.min, vbat.max) == (6.0, 8.4)
    assert a.electrical.pin_current_max.confidence == "assumed" and a.electrical.pin_current_max.source is not None
    assert a.board_pitch.status == "decided" and a.board_pitch.value == 15.0   # owner ruling R1 of 15 December 2026
    assert (a.bus_rules.can_terminators_per_bus, a.bus_rules.i2c_pullup_sets_per_bus) == (2, 1)
    assert [(h.x, h.y) for h in a.mechanical.holes] == [(5.08, 5.08), (85.09, 5.08), (8.89, 90.805), (82.55, 90.805)]
    b = public_cat.profile("GC-B")
    assert b.architecture == "linked_stacks" and b.battery_voltage_class.status == "undecided"
    assert {s.function for s in b.link_signals} >= {"CAN_B", "SHUTDOWN", "DEBUG_PORT"}
    assert not b.electrical.rails[SignalFunction.VBAT].known


def test_mission_rules():
    base = read_yaml(REPO / "examples" / "mission_1u.yaml")
    bad = dict(base, size="4U")
    with pytest.raises(DataError):
        validate(bad)
    assert validate(dict(bad, custom_size=True)).size == "4U"
    dup = dict(base, parts=base["parts"] + [dict(base["parts"][0])])
    with pytest.raises(DataError):
        validate(dup)
    mission = validate(base)
    assert [p.designator for p in mission.stack_parts("main")] == ["eps", "obc", "radio"]


def test_payload_contract_values_are_marked_assumed(public_cat):
    for cid in public_cat.ids("contract"):
        contract = public_cat.contract(cid)
        assert contract.provenance.confidence == "assumed"
        assert contract.mass_max.known and contract.volume_mm.known


def test_core_imports_nothing_outside_its_three_dependencies():
    """gencube.core must stay importable on its own: standard library, pydantic, yaml, jsonschema, and itself."""
    import ast
    import sys

    allowed = {"pydantic", "yaml", "jsonschema"}
    for path in (REPO / "src" / "gencube" / "core").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                if node.level:  # relative import: stays inside gencube.core
                    assert node.level == 1 or path.parent.name == "i18n", f"{path.name}: import leaves the core package"
                    continue
                names = [node.module]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            else:
                continue
            for name in names:
                top = name.split(".")[0]
                assert top in allowed or top in sys.stdlib_module_names, f"{path.name} imports {name}"
