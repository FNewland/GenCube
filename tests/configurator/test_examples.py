"""The three reference configurations: public tier in the repository, and the private store where it is present."""

import json

import jsonschema
import pytest
import yaml

from gencube.configurator import configure, to_markdown, to_yaml
from gencube.configurator.design import EXPORT_WATCH
from gencube.core import Catalogue

from cfg_helpers import PRIVATE, REPO, codes

EXAMPLES = REPO / "examples" / "configurator"
SCHEMA = json.loads((REPO / "schemas" / "gencube.design.1.schema.json").read_text(encoding="utf-8"))
REFERENCES = {"ref-1u-gc-a": ("1U", "GC-A"), "ref-3u-gc-a": ("3U", "GC-A"), "ref-6u-gc-b": ("6U", "GC-B")}


@pytest.fixture(scope="module")
def public():
    return Catalogue(root=REPO, use_private=False)


@pytest.mark.parametrize("name", REFERENCES)
def test_reference_configuration_on_the_public_tier(public, name):
    design = configure(public, EXAMPLES / f"{name}.yaml")
    r = design.report
    assert (r["mission"]["size"], r["mission"]["profile"]) == REFERENCES[name]
    assert not design.errors, [n.text() for n in design.errors]
    # commercial parts rest on vendor data: the design says so, with the list per part
    assert r["status"] == "incomplete" and r["completeness"]["items"] > 10
    for entry in r["completeness"]["parts"]:
        for item in entry["uploads"] + entry["define"]:
            assert item["text"]["en"].startswith("define or upload:") and item["text"]["fr"].startswith("définir ou téléverser :")
    # a reference design avoids permit-controlled parts
    assert r["export"]["reference_design_ok"] and r["export"]["flagged"] == []
    assert not any(public.part(p["part"]).category in EXPORT_WATCH for p in r["parts"])
    assert r["data_tiers"]["private_data_used"] is False
    assert all(c["fits"] for c in r["height_budget"]["columns"])
    assert r["budgets"]["power"]["orbit_average_w"] is not None
    # ruling D8: these references have parts with no recorded mass, so the total is a lower bound and the answer is unknown, never "fits"
    mass = r["budgets"]["mass"]
    assert mass["is_lower_bound"] and mass["unknown_mass"] and mass["limits"][0]["fits"] is None
    assert "mass_fit_unknown" in codes(design, "warning") and "mass_ok" not in codes(design)
    jsonschema.validate(yaml.safe_load(to_yaml(design)), SCHEMA)
    assert to_markdown(design, "en") and to_markdown(design, "fr")


def test_public_tier_uses_open_hardware_where_it_exists(public):
    for name in REFERENCES:
        design = configure(public, EXAMPLES / f"{name}.yaml")
        open_boards = [p["designator"] for p in design.report["parts"] if p.get("open_hardware") and p["placement"].get("stack")]
        assert {"obc", "radio"} <= set(open_boards)
        proposed = [a["designator"] for a in design.report["adapters"] if a["status"] == "proposed"]
        assert set(proposed) >= {"obc", "radio"}  # open pin tables give adapter builds without any vendor data


def test_6u_reference_has_stacks_and_a_link_plan(public):
    design = configure(public, EXAMPLES / "ref-6u-gc-b.yaml")
    assert set(design.report["stacks"]) == {"avionics", "payload", "power"}
    assert design.report["link_harness"]["power_home_stack"] == "power"
    assert {"link_pins_undecided", "battery_class_undecided"} <= codes(design)


def test_committed_reports_match_the_examples(public):
    for name in REFERENCES:
        design = configure(public, EXAMPLES / f"{name}.yaml")
        assert (EXAMPLES / "reports" / f"{name}.design.yaml").read_text(encoding="utf-8") == to_yaml(design)
        for lang in ("en", "fr"):
            assert (EXAMPLES / "reports" / f"{name}.design.{lang}.md").read_text(encoding="utf-8") == to_markdown(design, lang)


@pytest.mark.skipif(not (PRIVATE / "parts").is_dir(), reason="private store not present")
@pytest.mark.parametrize("name", REFERENCES)
def test_reference_configuration_with_the_private_store(name):
    design = configure(Catalogue(root=REPO, private=PRIVATE), EXAMPLES / f"{name}.yaml")
    if name == "ref-1u-gc-a":
        # Ruling R3 (adapter height 13.6 mm from the hardware design, was an assumed 10 mm): with the vendor pin tables the 1U
        # reference needs three adapters, and its stack is then 100.4 mm long against 93.5 mm usable. That is the one error.
        # For the owner: the 1U reference no longer fits once every board needs an adapter.
        assert [(n.code, round(n.params["used"], 1), n.params["internal"]) for n in design.errors] == [("height_over", 100.4, 93.5)]
    else:
        assert not design.errors, [n.text() for n in design.errors]
    assert design.report["data_tiers"]["private_data_used"] and design.report["status"] == "incomplete"
    assert all(a["status"] != "no_pin_table" for a in design.report["adapters"] if a["designator"] in ("eps", "obc", "radio"))


def test_antenna_coax_ends_at_the_radio_not_the_computer(public):
    """The coaxial cable of an antenna is planned to the mission's radio; with several radios the end is left to assign."""
    one = {h["id"]: h for h in configure(public, EXAMPLES / "ref-3u-gc-a.yaml").report["harness"]}
    assert one["W-antenna-rf"]["platform_end"] == "radio" and one["W-antenna-rf"]["platform_end_basis"] == "proposed"
    assert one["W-sun-port1"]["platform_end"] == "obc"                    # a sensor port still goes to the computer
    several = {h["id"]: h for h in configure(public, EXAMPLES / "ref-6u-gc-b.yaml").report["harness"]}
    assert several["W-antenna-rf"]["platform_end"] is None and several["W-antenna-rf"]["platform_end_basis"] == "to_assign"
