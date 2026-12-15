"""The form-factor tables: every size loads, the settled values are there, and every value has a source and a confidence."""

import pytest
from pydantic import BaseModel

from gencube.configurator.formfactor import FormFactor, load_form_factor, number
from gencube.core.values import Value

from cfg_helpers import REPO

SIZES = ["1U", "2U", "3U", "4U", "6U", "12U"]


@pytest.mark.parametrize("size", SIZES)
def test_every_size_loads_and_every_value_is_sourced(size):
    ff = load_form_factor(REPO, size)
    assert ff.size == size and ff.custom == (size == "4U")
    seen = 0

    def walk(node):
        nonlocal seen
        if isinstance(node, Value):
            seen += 1
            assert node.confidence is not None, f"{size}: a value without confidence"
            if node.value is not None:
                assert node.source is not None and node.source.title, f"{size}: {node.value} has no source"
                assert node.source.url, f"{size}: {node.value} has no source URL"
            else:
                assert node.confidence == "unknown" and node.note, f"{size}: an unknown value must say why"
        elif isinstance(node, BaseModel):
            for name in type(node).model_fields:
                walk(getattr(node, name))
        elif isinstance(node, dict):
            for value in node.values():
                walk(value)

    walk(ff)
    assert seen > 15


def test_settled_values_of_15_december():
    f3, f6, f12 = (load_form_factor(REPO, s) for s in ("3U", "6U", "12U"))
    assert number(f3.cds.rail_length_mm) == 340.5 and number(f6.cds.rail_length_mm) == 366.0 and number(f12.cds.rail_length_mm) == 366.0
    assert all(f.cds.rail_length_mm.confidence == "confirmed" for f in (f3, f6, f12))
    assert number(f6.dispensers["exolaunch-nova"].rail_length_mm) == 340.5
    xl = f6.dispensers["exolaunch-nova-xl"]
    assert number(xl.rail_length_mm) == 365.9 and xl.designation == "6U XL" and number(xl.mass_max_kg) == 16.0
    assert "XL" in xl.notes[0]["en"] and "XL" in xl.notes[0]["fr"]
    assert number(f6.dispensers["jssod-w6u-340"].mass_max_kg) == 10.2 and number(f6.dispensers["jssod-w6u-366"].mass_max_kg) == 10.8
    assert number(f6.dispensers["jssod-w6u-366"].ballistic_number_max_kg_m2) == 115
    assert "jssod" not in " ".join(f12.dispensers)


def test_specification_limits():
    masses = {"1U": 2.0, "2U": 4.0, "3U": 6.0, "6U": 12.0, "12U": 24.0}
    for size, mass in masses.items():
        cds = load_form_factor(REPO, size).cds
        assert number(cds.mass_max_kg) == mass
        assert number(cds.rf_silence_min) == 45 and number(cds.deployables_wait_min) == 30
        assert number(cds.deployment_switches_min) == 1 and number(cds.rf_inhibits_min) == 3 and number(cds.deployable_inhibits_min) == 3
        assert cds.rbf_pin["en"] and cds.rbf_pin["fr"]
    assert number(load_form_factor(REPO, "3U").cds.cog_limit_mm) == [20, 20, 70]
    assert number(load_form_factor(REPO, "6U").cds.cog_limit_mm) == [45, 20, 70]
    assert number(load_form_factor(REPO, "3U").cds.protrusion_max_mm) == 6.5
    assert load_form_factor(REPO, "12U").cds.protrusion_max_mm.confidence == "assumed"


def test_dispenser_variants():
    f3 = load_form_factor(REPO, "3U")
    assert {"exolaunch-nova", "exolaunch-nova-xl", "nanoracks-nrcsd", "jssod", "csd"} <= set(f3.dispensers)
    assert f3.dispensers["csd"].retention == "tab" and number(f3.dispensers["csd"].rail_length_mm) == [361.0, 366.0]
    nr = f3.dispensers["nanoracks-nrcsd"]
    assert nr.launch == "iss" and number(nr.mass_max_kg) == 4.8 and number(nr.deployment_switches_min) == 3
    assert "ground leg" in nr.switches_and_inhibits["en"]
    assert number(f3.dispensers["jssod"].mass_max_kg) == 3.99


def test_4u_is_custom_with_a_note():
    ff = load_form_factor(REPO, "4U")
    assert ff.custom and "custom size" in ff.note["en"] and "sur mesure" in ff.note["fr"]
    assert number(ff.cds.rail_length_mm) is None and number(ff.dispensers["exolaunch-nova"].rail_length_mm) == 454.0


def test_schema_file_is_current():
    import json

    stored = json.loads((REPO / "schemas" / "gencube.form_factor.1.schema.json").read_text(encoding="utf-8"))
    current = FormFactor.model_json_schema(by_alias=True)
    current["$id"] = "gencube.form_factor/1"
    assert stored == current
