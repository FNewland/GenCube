"""The configurator on constructed cases."""

import json

import jsonschema
import pytest
import yaml

from gencube.configurator import Parameters, configure, to_markdown, to_yaml

from cfg_helpers import board, box, codes, CORE, REPO, unit  # noqa: F401 (box is a fixture)

SCHEMA = json.loads((REPO / "schemas" / "gencube.design.1.schema.json").read_text(encoding="utf-8"))
I2C = lambda address, pullups="not_fitted": [{"type": "i2c", "instance": "A", "connector": "stack", "address": address, "pullups": pullups}]  # noqa: E731
CAN = lambda node, termination="not_fitted": [{"type": "can", "instance": "A", "connector": "stack", "node_id": node, "termination": termination}]  # noqa: E731


def stack(*ids, **kw):
    return [{"designator": i.split(".")[-1], "part": i, "stack": "main", "position": n, **kw} for n, i in enumerate(ids, 1)]


def clean(box):
    """Three boards on the core only, with addresses, one pull-up set and two terminators."""
    box.public(board("t.eps", "eps", buses=I2C(0x20) + CAN(1, "fitted"), grounding={"grounding_class": "rc_tied"},
                     inhibits=[{"kind": "rbf", "wiring": "opens battery positive"}]))
    box.public(board("t.obc", "obc", buses=I2C(0x21, "fitted") + CAN(2)))
    box.public(board("t.radio", "uhf_radio", buses=I2C(0x22) + CAN(3, "fitted")))
    return stack("t.eps", "t.obc", "t.radio")


def test_clean_design_is_complete_and_needs_no_adapter(box):
    design = configure(box.cat(), box.mission(clean(box)))
    r = design.report
    assert design.complete and r["status"] == "complete" and not design.errors
    assert [a["status"] for a in r["adapters"]] == ["none_needed"] * 3
    assert r["stacks"]["main"]["height_mm"] == 44.6 and r["height_budget"]["columns"][0]["fits"]
    assert {"pullups_ok", "terminators_ok", "mass_ok", "ground_ok", "export_none", "design_complete"} <= codes(design)
    assert r["data_tiers"]["private_data_used"] is False
    assert r["buses"]["i2c"]["A"]["pullups"]["proposed_at"] == ["obc"]
    assert r["buses"]["can"]["A"]["terminators"]["proposed_at"] == ["eps", "radio"]
    jsonschema.validate(yaml.safe_load(to_yaml(design)), SCHEMA)


def test_incomplete_design_lists_what_to_define_or_upload_in_both_languages(box):
    parts = clean(box)
    record = board("t.vendor", "sband_tx", buses=I2C(None))
    record["completeness"] = {**record["completeness"], "pins": {"status": "partial", "needs_upload": [{"item": "verify_pin_table", "vendor_document": "ACME ICD", "how_to_obtain": "nda"}]}}
    del record["mechanical"]["mass"]
    box.public(record)
    design = configure(box.cat(), box.mission(parts + [{"designator": "tx", "part": "t.vendor", "stack": "main", "position": 4}]))
    comp = design.report["completeness"]
    assert not design.complete and comp["status"] == "incomplete"
    entry = next(p for p in comp["parts"] if p["part"] == "t.vendor")
    assert entry["designators"] == ["tx"]
    assert entry["uploads"][0]["text"]["en"].startswith("define or upload:") and "ACME ICD" in entry["uploads"][0]["text"]["en"]
    assert entry["uploads"][0]["text"]["fr"].startswith("définir ou téléverser :") and "accord de confidentialité" in entry["uploads"][0]["text"]["fr"]
    assert {d["item"] for d in entry["define"]} == {"mass", "i2c_address"}
    assert all(set(d["text"]) == {"en", "fr"} for d in entry["define"])
    for lang, word in (("en", "INCOMPLETE"), ("fr", "INCOMPLÈTE")):
        assert word in to_markdown(design, lang)


def test_adapter_build_with_link_blocked_pins_and_checks(box):
    pins = {k: v for k, v in CORE.items() if k not in ("H2-27", "H2-28")}
    pins.update({"H1-45": {"function": "P3V3", "direction": "in"}, "H1-10": {"function": "UART_TX"}, "H1-12": {"function": "UART_RX"}, "H1-30": {"function": "INH_RBF"}})
    box.public(board("t.obc", "obc", pins=pins, buses=I2C(0x21, "fitted")))
    box.public(board("t.eps", "eps", buses=I2C(0x20) + CAN(1, "fitted")))
    mission = box.mission(stack("t.eps", "t.obc"), harness=[{"id": "W1", "from": "obc", "to": "payload", "port_class": "P4"}],
                          payload={"name": "P", "contract": "1u-gc-a"})
    design = configure(box.cat(), mission)
    entry = next(a for a in design.report["adapters"] if a["designator"] == "obc")
    build = design.builds["obc"]
    assert entry["blank"] == "computer" and entry["status"] == "proposed"
    assert entry["links"] == [{"link": "L1", "function": "P3V3", "backbone_pin": "H2-27", "board_pin": "H1-45"}]
    assert {"H1-10", "H1-12", "H1-30", "H1-45"} <= set(build.blocked_pins)
    assert [(b.port_class, b.board_pins) for b in build.harness_breakouts] == [("P4", ["H1-10", "H1-12"])]
    text = " ".join(c["en"] for c in build.checks_required)
    assert "Before the catalogue board is fitted" in text and "H1-45->H2-27" in text and "switch terminals" in text and "60 ohm" in text
    assert all(set(c) == {"en", "fr"} for c in build.checks_required)
    slot = next(s for s in design.report["stacks"]["main"]["slots"] if s["designator"] == "obc")
    assert slot["adapter"] == "computer" and slot["height_mm"] == 28.6
    assert design.report["budgets"]["mass"]["adapters"]["count"] == 1


def test_unspecified_can_needs_confirmation_and_i2c_b_use_gets_an_adapter(box):
    pins = dict(CORE)
    pins.update({"H1-1": {"function": "CAN_A_UNSPEC", "vendor_name": "CAN"}, "H1-3": {"function": "CAN_A_UNSPEC", "vendor_name": "CAN"},
                 "H1-21": {"function": "GPIO", "vendor_name": "PAYLOAD_IO"}})
    box.public(board("t.obc", "obc", pins=pins, buses=I2C(0x21, "fitted")))
    box.public(board("t.eps", "eps", buses=I2C(0x20) + CAN(1, "fitted")))
    design = configure(box.cat(), box.mission(stack("t.eps", "t.obc")))
    found = design.report["stack_checks"]["main"]["findings"]
    by_code = {f["code"]: f for f in found}
    assert by_code["needs_confirmation"]["severity"] == "warning" and "needs confirmation" in by_code["needs_confirmation"]["text"]["en"]
    assert "à confirmer" in by_code["needs_confirmation"]["text"]["fr"]
    assert not [f for f in found if f.get("pin") in ("H1-1", "H1-3") and f["severity"] == "error"]
    assert "owner ruling" in by_code["i2c_b_adapter"]["text"]["en"] and "adapter that leaves the pin open" in by_code["i2c_b_adapter"]["text"]["en"]
    entry = next(a for a in design.report["adapters"] if a["designator"] == "obc")
    assert entry["confirm_pins"] == ["H1-1", "H1-3"] and "H1-21" in entry["hazard_pins"]
    assert "H1-21" in design.builds["obc"].blocked_pins
    assert any("H1-1, H1-3" in c["en"] for c in design.builds["obc"].checks_required)


def test_one_bus_on_both_pin_pairs_is_not_allowed_to_bridge_the_buses(box):
    pins = dict(CORE)
    pins.update({"H1-21": {"function": "I2C_A_SCL", "fitting": "optional"}, "H1-23": {"function": "I2C_A_SDA", "fitting": "optional"}})
    box.public(board("t.mtq", "magnetorquer", pins=pins, buses=I2C(0x10)))
    box.public(board("t.eps", "eps", buses=I2C(0x20, "fitted")))
    design = configure(box.cat(), box.mission(stack("t.eps", "t.mtq")))
    assert "bus_bridge_open" in codes(design)
    assert {"H1-21", "H1-23"} <= set(design.builds["mtq"].blocked_pins)
    assert "B" not in design.report["buses"]["i2c"] and [m["designator"] for m in design.report["buses"]["i2c"]["A"]["members"]] == ["eps", "mtq"]


def test_i2c_clash_and_pullups_are_resolved_from_the_option_sheet(box):
    options = {
        "address": {"default": "a20", "choices": {"a20": {}, "a24": {"patch": {"buses": I2C(0x24, "fitted")}}}},
        "pullups": {"default": "fitted", "choices": {"fitted": {}, "removed": {"patch": {"buses": I2C(0x20, "not_fitted")}}}},
    }
    box.public(board("t.eps", "eps", buses=I2C(0x20, "fitted")))
    box.public(board("t.obc", "obc", buses=I2C(0x21, "fitted")))
    box.public(board("t.sensor", "magnetometer", buses=I2C(0x20, "fitted"), options=options))
    design = configure(box.cat(), box.mission(stack("t.eps", "t.obc", "t.sensor")))
    proposals = design.report["buses"]["option_proposals"]
    assert {"designator": "sensor", "option": "address", "choice": "a24"}.items() <= proposals[0].items() and proposals[0]["result"] == "0x24"
    assert "i2c_clash_resolved" in codes(design, "warning") and "i2c_clash" not in codes(design)
    assert "pullups_too_many" in codes(design, "error")
    settings = {s["designator"]: s for s in design.report["buses"]["i2c"]["A"]["pullups"]["settings"]}
    assert settings["sensor"]["by"] == "option" and settings["sensor"]["choice"] == "removed" and settings["eps"]["by"] == "link_or_rework"
    assert design.report["buses"]["i2c"]["A"]["pullups"]["proposed_at"] == ["obc"]
    # without any option the clash stays an error
    box.public(board("t.sensor2", "magnetometer", buses=I2C(0x21)))
    again = configure(box.cat(), box.mission(stack("t.eps", "t.obc", "t.sensor2")))
    assert "i2c_clash" in codes(again, "error")


def test_can_ids_are_proposed_and_terminators_counted(box):
    box.public(board("t.eps", "eps", buses=CAN(1, "fitted")))
    box.public(board("t.obc", "obc", buses=CAN(None, "fitted")))
    box.public(board("t.radio", "uhf_radio", buses=CAN(1, "fitted")))
    box.public(unit("t.wheel", "reaction_wheel", buses=[{"type": "can", "connector": "J1", "termination": "unknown"}]))
    parts = stack("t.eps", "t.obc", "t.radio") + [{"designator": "wheel", "part": "t.wheel", "slot": "bracket", "quantity": 3}]
    design = configure(box.cat(), box.mission(parts))
    members = {m["designator"]: m for m in design.report["buses"]["can"]["A"]["members"]}
    assert members["wheel"]["via"] == "harness" and members["radio"]["proposed"] == 2 and members["obc"]["proposed"] == 3 and members["wheel"]["proposed"] == [4, 5, 6]
    assert {"can_id_clash_resolved", "can_id_proposed", "can_id_reassign", "terminators_too_many"} <= codes(design)
    assert design.report["buses"]["can"]["A"]["terminators"]["proposed_at"] == ["eps", "wheel"]


def test_height_budget_and_pitch_parameter(box):
    parts = clean(box)
    for i in range(4):
        box.public(board(f"t.b{i}"))
    mission = box.mission(parts + [{"designator": f"b{i}", "part": f"t.b{i}", "stack": "main", "position": 4 + i} for i in range(4)])
    design = configure(box.cat(), mission)
    assert "height_over" in codes(design, "error") and design.report["height_budget"]["internal_length_mm"] == 93.5
    # length between the end adapters, as the mechanical check states it: 5 + 6 x 15 + 1.6 + 8 (rulings R1 and R3)
    assert design.report["stacks"]["main"]["height_mm"] == 104.6
    assert "pitch_undecided" not in codes(design)
    assert design.report["parameters"]["board_pitch_mm"]["basis"] == "profile" and design.report["parameters"]["board_pitch_mm"]["value"] == 15.0
    wide = configure(box.cat(), mission, Parameters(pitch_mm=16.0))
    assert wide.report["stacks"]["main"]["height_mm"] == 110.6 and "pitch_undecided" not in codes(wide)
    assert wide.report["parameters"]["board_pitch_mm"] == {"value": 16.0, "basis": "parameter", "profile_status": "decided", "candidates": [15.0, 15.24, 16.0]}
    roomy = configure(box.cat(), mission, Parameters(end_allowance_mm=5.0))
    assert "height_over" not in codes(roomy)
    tall = board("t.tall")
    tall["mechanical"]["height_above_mm"] = 20.0
    box.public(tall)
    one = configure(box.cat(), box.mission(stack("t.eps", "t.tall")))
    assert one.report["stacks"]["main"]["slots"][1]["pitches"] == 2


def test_stack_order_is_proposed_when_positions_are_missing(box):
    clean(box)
    parts = [{"designator": d, "part": f"t.{d}", "stack": "main"} for d in ("radio", "obc", "eps")]
    design = configure(box.cat(), box.mission(parts))
    assert design.report["stacks"]["main"]["order"] == ["eps", "obc", "radio"] and design.report["stacks"]["main"]["order_used"] == "proposed"
    given = [{"designator": d, "part": f"t.{d}", "stack": "main", "position": n} for n, d in enumerate(("radio", "obc", "eps"), 1)]
    kept = configure(box.cat(), box.mission(given))
    assert kept.report["stacks"]["main"]["order"] == ["radio", "obc", "eps"] and "order_differs" in codes(kept)
    forced = configure(box.cat(), box.mission(given), Parameters(reorder=True))
    assert forced.report["stacks"]["main"]["order"] == ["eps", "obc", "radio"]


def test_mass_centre_of_gravity_and_power_by_mode(box):
    parts = clean(box)
    heavy = board("t.heavy", "battery", buses=[])
    heavy["mechanical"]["mass"] = {"value": 1900, "unit": "g"}
    box.public(heavy)
    modes = {
        "idle": {"duty": 0.5, "power_w": {"eps": 0.2}},
        "busy": {"duty": 0.5, "power_w": {"eps": 0.2, "radio": 30.0, "payload": 2.0}},
    }
    mission = box.mission(parts + [{"designator": "bat", "part": "t.heavy", "stack": "main", "position": 4}], operations={"modes": modes},
                          payload={"name": "P", "contract": "1u-gc-a", "mass": 100})
    design = configure(box.cat(), mission)
    mass = design.report["budgets"]["mass"]
    assert mass["parts_known_g"] == 2080.0 and mass["payload_g"] == 100 and mass["total_g"] == pytest.approx(2180 * 1.05)
    assert "mass_over" in codes(design, "error") and mass["limits"][0]["fits"] is False and not mass["is_lower_bound"]
    cog = design.report["budgets"]["centre_of_gravity"]
    assert cog["estimate_mm"][0] == 0.0 and cog["estimate_mm"][2] != 0 and "point mass" in cog["assumption"]["en"]
    power = design.report["budgets"]["power"]
    assert power["modes"]["idle"]["total_w"] == pytest.approx(0.2 + 0.5 + 0.5 + 0.5)  # record loads where the mode table is silent
    assert power["modes"]["busy"]["total_w"] == pytest.approx(0.2 + 0.5 + 30.0 + 0.5 + 2.0)
    assert power["orbit_average_w"] == pytest.approx((1.7 + 33.2) / 2)
    assert power["modes"]["busy"]["battery_bus"]["limit_a"] == 4.0 and "bus_current_over" in codes(design, "error")
    assert power["pin_current_assumption"]["value"] == 2.0 and power["pin_current_assumption"]["confidence"] == "assumed"
    assert "power_fallback" in codes(design)
    one = configure(box.cat(), mission, Parameters(dispenser="exolaunch-nova"))
    assert [x["against"] for x in one.report["budgets"]["mass"]["limits"]] == ["cds", "exolaunch-nova"]
    assert "dispenser_unknown" in codes(configure(box.cat(), mission, Parameters(dispenser="nowhere")))


def test_unknown_mass_makes_the_total_a_lower_bound(box):
    parts = clean(box)
    record = board("t.nomass")
    del record["mechanical"]["mass"]
    box.public(record)
    design = configure(box.cat(), box.mission(parts + [{"designator": "x", "part": "t.nomass", "stack": "main", "position": 4}]))
    assert design.report["budgets"]["mass"]["is_lower_bound"] and "mass_lower_bound" in codes(design, "warning")
    assert not design.complete


def test_payload_against_contract(box):
    parts = clean(box)
    payload = {"name": "P", "contract": "1u-gc-a", "mass": 500, "volume_mm": [90, 96, 30], "power": {"P5V": 2.0}, "data_interfaces": ["P1", "P9"], "thermal_class": "T1"}
    design = configure(box.cat(), box.mission(parts, payload=payload))
    checks = {c["item"]: c["fits"] for c in design.report["payload_contract"]["checks"]}
    assert checks == {"mass": False, "volume": True, "power_P5V": False, "data_interfaces": False, "thermal_class": False}
    assert sum(1 for n in design.notes if n.code == "contract_over") == 4
    assert "contract_placeholder" in codes(design)
    note = next(n for n in design.notes if n.code == "contract_over")
    assert "payload mass" in note.text("en") and "masse de la charge utile" in note.text("fr")


def test_thermal_sums_and_the_measured_conductance_warning(box):
    parts = clean(box)
    hot = board("t.hot", "sband_tx", buses=[])
    hot["power"]["loads"] = {"nominal": {"value": 1.5, "unit": "W"}}
    box.public(hot)
    strap = board("t.strap", "payload_processor", buses=[])
    strap["power"]["loads"] = {"nominal": {"value": 3.0, "unit": "W"}}
    strap["thermal"] = {"thermal_class": "T1"}
    box.public(strap)
    odd = board("t.odd", buses=[])
    odd["thermal"] = {"thermal_class": "T4"}
    box.public(odd)
    extra = [{"designator": d, "part": f"t.{d}", "stack": "main", "position": 4 + n} for n, d in enumerate(("hot", "strap", "odd"))]
    design = configure(box.cat(), box.mission(parts + extra), Parameters(end_allowance_mm=0))
    group = design.report["thermal"]["groups"]["main"]
    rows = {r["designator"]: r for r in group["units"]}
    assert rows["hot"]["fits"] is False and rows["strap"]["fits"] is True and rows["strap"]["capacity_w"] == 4.0
    assert group["sums"]["T0"]["units"] == 4 and group["sums"]["T0"]["dissipation_w"] == 3.0 and group["sums"]["T0"]["capacity_w"] == 4.0
    assert {"thermal_over", "thermal_t4", "thermal_conductance"} <= codes(design)
    assert "0.05 to 1.04 W/K" in design.report["thermal"]["warning"]["en"] and "0,05 à 1,04 W/K" in design.report["thermal"]["warning"]["fr"]
    assert design.report["thermal"]["capacities"]["T0"] == {"capacity_w": 1.0, "confidence": "assumed", "rule": design.report["thermal"]["capacities"]["T0"]["rule"]}


def test_grounding_mix(box):
    box.public(board("t.eps", "eps", buses=[], grounding={"grounding_class": "hard_tied"}))
    box.public(board("t.obc", "obc", buses=[], grounding={"grounding_class": "hard_tied"}))
    box.public(board("t.radio", "uhf_radio", buses=[], grounding={"grounding_class": "rf"}))
    box.public(board("t.x", buses=[], grounding={"grounding_class": "unknown"}))
    design = configure(box.cat(), box.mission(stack("t.eps", "t.obc", "t.radio", "t.x")))
    assert "ground_multiple_hard" in codes(design, "error")
    assert {"ground_hard_not_eps", "ground_unknown"} <= codes(design, "warning") and "ground_rf" in codes(design, "info")
    assert design.report["grounding"]["by_class"] == {"hard_tied": ["eps", "obc"], "rf": ["radio"], "unknown": ["x"]}
    assert not design.complete  # the unknown class is something to define


def test_export_flags_and_the_legal_notice(box):
    parts = clean(box)
    box.public(unit("t.gnss", "gnss", export_control={"status": "unknown"}))
    box.public(unit("t.thruster", "propulsion", export_control={"status": "permit_required", "basis": "vendor statement"}))
    box.public(unit("t.tracker", "star_tracker"))
    extra = [{"designator": d, "part": f"t.{d}", "slot": "tray"} for d in ("gnss", "thruster", "tracker")]
    design = configure(box.cat(), box.mission(parts + extra))
    export = design.report["export"]
    assert [f["designator"] for f in export["flagged"]] == ["gnss", "thruster", "tracker"] and export["reference_design_ok"] is False
    flags = {f["designator"]: f for f in export["flagged"]}
    assert flags["thruster"]["flag"] == "controlled" and flags["gnss"]["flag"] == "check" and "20 arcsec" in flags["tracker"]["text"]["en"]
    assert "not guaranteed" in export["legal_notice"]["en"] and "ne sont pas garantis" in export["legal_notice"]["fr"]
    assert design.report["summary"]["reference_design_ok"] is False
    for lang in ("en", "fr"):
        assert export["legal_notice"][lang] in to_markdown(design, lang)
    assert configure(box.cat(), box.mission(parts)).report["export"]["reference_design_ok"] is True


def test_harness_plan_is_keyed_on_part_variant_and_revision(box):
    parts = clean(box)
    sensor = unit("t.sun", "sun_sensor")
    sensor["identity"].update(variant="D60", revision="C")
    box.public(sensor)
    bare = unit("t.wheel", "reaction_wheel")
    del bare["ports"], bare["connectors"]
    box.public(bare)
    release = unit("t.release", "antenna_release")
    release["ports"] = {"burn": {"port_class": "P10", "connector": "J1"}}
    box.public(release)
    extra = [{"designator": "sun", "part": "t.sun", "slot": "+X panel", "quantity": 2}, {"designator": "wheel", "part": "t.wheel", "slot": "bracket"},
             {"designator": "release", "part": "t.release", "slot": "+Z"}]
    design = configure(box.cat(), box.mission(parts + extra, harness=[{"id": "W9", "from": "obc", "to": "ghost", "port_class": "P1"}]))
    harness = {h["id"]: h for h in design.report["harness"]}
    assert harness["W-sun-main"]["harness_key"] == "t.sun|D60|C|main" and harness["W-sun-main"]["port_class"] == "P3" and harness["W-sun-main"]["platform_end"] == "obc"
    assert harness["W-sun-main"]["pin_data"] == "recorded" and harness["W-sun-main"]["quantity"] == 2
    assert harness["W-wheel-port1"]["port_class_basis"] == "category_default" and harness["W-wheel-port1"]["pin_data"] == "define_or_upload"
    assert harness["W-release-burn"]["platform_end"] == "eps"  # power-side classes start at the power system
    assert harness["W-inhibits"]["port_class_basis"] == "owner_ruling" and harness["W-inhibits"]["pin_data"] == "recorded"
    assert "harness_unknown_end" in codes(design, "error")
    defined = {d["item"] for p in design.report["completeness"]["parts"] if p["part"] == "t.wheel" for d in p["define"]}
    assert {"port_class", "connector_pin_tables"} <= defined


def test_gc_b_short_stacks_get_a_link_harness_plan(box):
    box.public(board("t.eps", "eps", buses=I2C(0x20) + CAN(1, "fitted")))
    box.public(board("t.obc", "obc", buses=I2C(0x21, "fitted") + CAN(2)))
    box.public(board("t.radio", "uhf_radio", buses=I2C(0x22) + CAN(3, "fitted")))
    parts = [{"designator": "eps", "part": "t.eps", "stack": "power", "position": 1}, {"designator": "obc", "part": "t.obc", "stack": "avionics", "position": 1},
             {"designator": "radio", "part": "t.radio", "stack": "avionics", "position": 2}]
    mission = box.mission(parts, size="6U", profile="GC-B")
    design = configure(box.cat(), mission)
    link = design.report["link_harness"]
    assert link["power_home_stack"] == "power" and {l["id"] for l in link["links"]} == {"L-avionics-power", "P-power-avionics", "L-debug"}
    assert link["can_terminator_ends"] == ["avionics", "power"]
    assert {"battery_class_undecided", "link_pins_undecided"} <= codes(design, "warning")
    assert design.report["stacks"]["avionics"]["column"] == 0 and design.report["stacks"]["power"]["column"] == 1
    assert design.report["stacks"]["power"]["column_centre_mm"] == [56.575, 0.0]
    assert design.report["height_budget"]["rail_length_mm"] == 366.0
    assert "battery_bus" not in design.report["budgets"]["power"]["modes"].get("x", {})
    chosen = configure(box.cat(), mission, Parameters(battery_class="4S"))
    assert chosen.report["parameters"]["battery_class"]["vbat_v"] == [12.0, 16.8] and "battery_class_assumed" in codes(chosen)
    # the buses span the stacks: one pull-up set and two terminators for the whole spacecraft
    assert {"pullups_ok", "terminators_ok"} <= codes(design)
    single = configure(box.cat(), box.mission(parts[:1], size="6U", profile="GC-B"))
    assert "single_stack_gc_b" in codes(single)
    wrong = configure(box.cat(), box.mission(parts, size="1U", profile="GC-A"))
    assert "several_stacks_gc_a" in codes(wrong, "error")


def test_private_data_is_flagged_in_the_report(box):
    parts = clean(box)
    headline = board("t.vendor", "sband_tx", pins={}, buses=[])
    box.public(headline)
    box.private("t.vendor", {"stack": {"pins": {**CORE, "H1-33": {"function": "GPIO", "vendor_name": "SECRETNET"}}}})
    mission = box.mission(parts + [{"designator": "tx", "part": "t.vendor", "stack": "main", "position": 4}])
    design = configure(box.cat(), mission)
    assert design.report["data_tiers"]["private_data_used"] is True
    assert "Keep it out of the public repository" in to_yaml(design).splitlines()[1]
    assert next(a for a in design.report["adapters"] if a["designator"] == "tx")["private_data"] is True
    public = configure(box.cat(use_private=False), mission)
    assert public.report["data_tiers"]["private_data_used"] is False
    assert next(a for a in public.report["adapters"] if a["designator"] == "tx")["status"] == "no_pin_table"
    assert "H1-33" not in to_yaml(public) and "adapter_unknown" in codes(public)


def test_unknown_part_and_open_option_are_reported(box):
    parts = clean(box)
    box.public(board("t.opt", buses=[], options={"mode": {"choices": {"a": {}, "b": {}}}}))
    mission = box.mission(parts + [{"designator": "opt", "part": "t.opt", "stack": "main", "position": 4}, {"designator": "ghost", "part": "t.nowhere", "slot": "x"}])
    design = configure(box.cat(), mission)
    assert "part_error" in codes(design, "error") and "option_open" in codes(design, "warning")
    assert design.report["completeness"]["unresolved_parts"] == ["ghost"] and not design.complete


def test_markdown_report_in_both_languages(box):
    design = configure(box.cat(), box.mission(clean(box), operations={"modes": {"safe": {"name": {"en": "Safe", "fr": "Survie"}}}}))
    en, fr = to_markdown(design, "en"), to_markdown(design, "fr")
    for heading in ("## Parts", "## Stack order and slot plan", "## Adapter builds", "## Harness plan", "## Mass", "## Thermal classes", "## Export status", "## Completeness"):
        assert heading in en
    for heading in ("## Pièces", "## Réalisations d'adaptateur", "## Plan de harnais", "## Masse", "## Classes thermiques", "## Statut d'exportation", "## Complétude"):
        assert heading in fr
    assert "The design is COMPLETE" in en and "La conception est COMPLÈTE" in fr and "Survie" in fr
    assert "15,00" in fr and "15.00" in en  # decimal comma in French
    assert to_markdown(design) == en  # the mission's language by default
