"""Tests for the owner rulings and review defects of 15 December 2026 that touch the configurator (R1, R3, R4, D5, D7, D8, D10)."""

import yaml

from gencube.configurator import Parameters, configure, to_markdown
from gencube.core import Catalogue
from gencube.core.check import supply_state
from gencube.core.part import PartRecord

from cfg_helpers import CORE, REPO, board, box, codes, unit  # noqa: F401 (box is a fixture)

EXAMPLES = REPO / "examples" / "configurator"
I2C = lambda address, pullups="not_fitted": [{"type": "i2c", "instance": "A", "connector": "stack", "address": address, "pullups": pullups}]  # noqa: E731
CAN = lambda node, termination="not_fitted": [{"type": "can", "instance": "A", "connector": "stack", "node_id": node, "termination": termination}]  # noqa: E731


def stack(*ids):
    return [{"designator": i.split(".")[-1], "part": i, "stack": "main", "position": n} for n, i in enumerate(ids, 1)]


def three_boards(box):
    box.public(board("t.eps", "eps", buses=I2C(0x20) + CAN(1, "fitted")))
    box.public(board("t.obc", "obc", buses=I2C(0x21, "fitted") + CAN(2)))
    box.public(board("t.radio", "uhf_radio", buses=I2C(0x22) + CAN(3, "fitted")))
    return stack("t.eps", "t.obc", "t.radio")


def modes(**power):
    return {"operations": {"modes": {"nominal": {"duty": {"value": 1.0}, "power_w": {k: {"value": v, "unit": "W"} for k, v in power.items()}}}}}


def test_r1_pitch_comes_from_the_profile_and_an_undecided_profile_still_warns(box):
    design = configure(box.cat(), box.mission(three_boards(box)))
    assert design.report["parameters"]["board_pitch_mm"]["value"] == 15.0 and design.report["parameters"]["board_pitch_mm"]["basis"] == "profile"
    assert "pitch_undecided" not in codes(design)
    path = box.root / "data" / "profiles" / "gc-a.yaml"
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    raw["board_pitch"].update(status="undecided", value=None)
    path.write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    undecided = configure(box.cat(), box.mission(stack("t.eps", "t.obc", "t.radio")))
    assert "pitch_undecided" in codes(undecided, "warning") and undecided.report["parameters"]["board_pitch_mm"]["basis"] == "assumed"


def test_r3_adapter_height_is_read_from_the_hardware_design(box):
    from gencube.hw.layout import adapter_height_mm

    pins = {k: v for k, v in CORE.items() if k not in ("H2-27", "H2-28")}
    pins["H1-45"] = {"function": "P3V3", "direction": "in"}
    box.public(board("t.obc", "obc", pins=pins, buses=I2C(0x21, "fitted")))
    box.public(board("t.eps", "eps", buses=I2C(0x20) + CAN(1, "fitted")))
    design = configure(box.cat(), box.mission(stack("t.eps", "t.obc")))
    hw_value, known = adapter_height_mm("computer")
    assert hw_value == 13.6
    assert design.report["parameters"]["adapter_height_mm"] == {"value": hw_value, "basis": "hardware" if known else "hardware_estimate"}
    slot = design.report["stacks"]["main"]["slots"][1]
    assert slot["adapter"] == "computer" and slot["adapter_height_mm"] == 13.6
    # 5 mm first gap, one pitch, 13.6 mm of adapter, the board and the 8 mm last gap
    assert design.report["stacks"]["main"]["height_mm"] == 5.0 + 15.0 + 13.6 + 1.6 + 8.0
    other = configure(box.cat(), box.mission(stack("t.eps", "t.obc")), Parameters(adapter_height_mm=10.0))
    assert other.report["parameters"]["adapter_height_mm"] == {"value": 10.0, "basis": "parameter"}


def test_r3_configurator_and_mechanical_check_state_one_stack_length():
    from gencube.mech.mission import check_mission, stack_names

    public = Catalogue(root=REPO, use_private=False)
    for name in ("ref-1u-gc-a", "ref-3u-gc-a", "ref-6u-gc-b"):
        mission = EXAMPLES / f"{name}.yaml"
        design = configure(public, mission)
        for stack_name in stack_names(mission):
            result, info = check_mission(mission, stack=stack_name)
            assert result.stack_length_mm == design.report["stacks"][stack_name]["height_mm"], (name, stack_name)
            adapters = [s["designator"] for s in design.report["stacks"][stack_name]["slots"] if s["adapter_height_mm"] > 0]
            assert info["adapters"] == adapters


def test_r4_mode_power_is_multiplied_by_quantity_as_in_generate(box, tmp_path):
    from gencube.analysis import resolve

    parts = three_boards(box)
    box.public(unit("t.sun"))
    parts.append({"designator": "sun", "part": "t.sun", "slot": "panels", "quantity": 3})
    mission = box.mission(parts, **modes(eps=0.3, obc=0.5, radio=0.2, sun=0.1))
    design = configure(box.cat(), mission)
    mode = design.report["budgets"]["power"]["modes"]["nominal"]
    assert next(x for x in mode["loads"] if x["designator"] == "sun")["power_w"] == 0.1 * 3
    assert mode["total_w"] == round(0.3 + 0.5 + 0.2 + 0.3, 3)
    resolved = resolve(mission, None, box.cat())
    assert resolved.mode_power("nominal")[0] == design.report["budgets"]["power"]["modes"]["nominal"]["total_w"]


def test_d7_reference_power_agrees_between_configurator_and_generate():
    from gencube.analysis import resolve

    public = Catalogue(root=REPO, use_private=False)
    for name in ("ref-1u-gc-a", "ref-3u-gc-a", "ref-6u-gc-b"):
        design = configure(public, EXAMPLES / f"{name}.yaml")
        resolved = resolve(EXAMPLES / f"{name}.yaml", None, public)
        for mode_id, mode in design.report["budgets"]["power"]["modes"].items():
            total, unknown = resolved.mode_power(mode_id)
            assert round(total, 3) == mode["total_w"], (name, mode_id)
            assert sorted(unknown) == sorted(mode["unknown"]), (name, mode_id)


def test_d7_payload_power_not_stated_is_unknown_not_zero(box):
    payload = {"name": "P", "contract": "1u-gc-a", "mass": {"value": 100, "unit": "g"}}
    mission = box.mission(three_boards(box), payload=payload, **modes(eps=0.3, obc=0.5, radio=0.2))
    design = configure(box.cat(), mission)
    mode = design.report["budgets"]["power"]["modes"]["nominal"]
    assert mode["payload_w"] is None and "payload" in mode["unknown"] and mode["is_lower_bound"]
    assert next(x for x in mode["loads"] if x["designator"] == "payload") == {"designator": "payload", "power_w": None, "basis": "unknown"}
    assert "payload_power_unknown" in codes(design, "warning")
    stated = configure(box.cat(), box.mission(stack("t.eps", "t.obc", "t.radio"), payload=payload, **modes(eps=0.3, obc=0.5, radio=0.2, payload=0.0)))
    mode = stated.report["budgets"]["power"]["modes"]["nominal"]
    assert mode["payload_w"] == 0.0 and not mode["is_lower_bound"] and "payload_power_unknown" not in codes(stated)


def test_d8_mass_fit_is_unknown_on_a_lower_bound(box):
    parts = three_boards(box)
    known = configure(box.cat(), box.mission(parts))
    assert known.report["budgets"]["mass"]["limits"][0]["fits"] is True and "mass_ok" in codes(known)
    blind = board("t.blind")
    del blind["mechanical"]["mass"]
    box.public(blind)
    design = configure(box.cat(), box.mission(parts + [{"designator": "blind", "part": "t.blind", "stack": "main", "position": 4}]))
    mass = design.report["budgets"]["mass"]
    assert mass["is_lower_bound"] and mass["unknown_mass"] == ["blind"]
    assert all(limit["fits"] is None for limit in mass["limits"] if limit["limit_kg"] is not None)
    assert "mass_fit_unknown" in codes(design, "warning") and "mass_ok" not in codes(design)
    assert "unknown (lower bound" in to_markdown(design, "en") and "inconnu (borne inférieure" in to_markdown(design, "fr")
    # a lower bound that is already over the limit is still reported as over
    heavy = board("t.heavy")
    heavy["mechanical"]["mass"] = {"value": 5000, "unit": "g"}
    box.public(heavy)
    over = configure(box.cat(), box.mission(parts + [{"designator": "blind", "part": "t.blind", "stack": "main", "position": 4},
                                                     {"designator": "heavy", "part": "t.heavy", "slot": "bay"}]))
    assert over.report["budgets"]["mass"]["limits"][0]["fits"] is False and "mass_over" in codes(over, "error")


def test_d5_a_board_with_unidentified_supply_pins_left_open_makes_the_design_incomplete(box):
    pins = {k: v for k, v in CORE.items() if k not in ("H2-25", "H2-26", "H2-27", "H2-28")}
    pins["H1-49"] = {"function": "P_OTHER", "vendor_name": "EPS_3V3_OBC"}
    box.public(board("t.obc", "obc", pins=pins, buses=I2C(0x21, "fitted")))
    box.public(board("t.eps", "eps", buses=I2C(0x20) + CAN(1, "fitted")))
    design = configure(box.cat(), box.mission(stack("t.eps", "t.obc")))
    assert "board_supply_undefined" in codes(design, "warning")
    entry = next(a for a in design.report["adapters"] if a["designator"] == "obc")
    assert entry["supply"] == {"state": "open_unidentified", "pins": ["H1-49"]}
    assert design.report["status"] == "incomplete"
    define = [d["item"] for p in design.report["completeness"]["parts"] if p["part"] == "t.obc" for d in p["define"]]
    assert "supply_rail" in define
    text = next(n.text("en") for n in design.notes if n.code == "board_supply_undefined")
    assert "H1-49 (EPS_3V3_OBC)" in text


def test_d5_reference_3u_obc_is_flagged_and_a_powered_board_is_not():
    public = Catalogue(root=REPO, use_private=False)
    design = configure(public, EXAMPLES / "ref-3u-gc-a.yaml")
    flagged = {n.part for n in design.notes if n.code == "board_supply_undefined"}
    assert flagged == {"obc"}
    text = next(n.text("en") for n in design.notes if n.code == "board_supply_undefined")
    assert all(pin in text for pin in ("H1-47", "H1-48", "H1-49", "H1-50"))


def test_d5_supply_state_cases():
    def part(pins, category="obc"):
        return PartRecord.model_validate(board("t.x", category, pins=pins))

    rail = {"H1-45": {"function": "P3V3", "direction": "in"}, "H2-29": {"function": "GND"}}
    assert supply_state(part(rail), ["H1-45"]) == ("powered", ["H1-45"])
    assert supply_state(part(rail), []) == ("open_rail", ["H1-45"])           # a named rail input left open: the build is wrong
    assert supply_state(part({"H1-49": {"function": "P_OTHER"}}), []) == ("open_unidentified", ["H1-49"])
    assert supply_state(part({"H2-29": {"function": "GND"}}), []) == ("no_supply_pin", [])
    assert supply_state(part({}), []) == ("unknown", [])
    assert supply_state(part(rail, "eps"), []) == ("source", [])
    # a pin on which the board feeds the rail is not a supply input
    assert supply_state(part({"H2-27": {"function": "P3V3", "direction": "out"}}), ["H2-27"])[0] == "no_supply_pin"


def test_d10_mechanical_parts_are_in_the_catalogue_with_their_masses():
    public = Catalogue(root=REPO, use_private=False)
    records = sorted((REPO / "hardware" / "mechanical" / "records").glob("gencube.mech.*.yaml"))
    assert len(records) >= 9
    for path in records:
        copy = REPO / "catalogue" / "parts" / path.name
        assert copy.read_text(encoding="utf-8") == path.read_text(encoding="utf-8"), f"{path.name}: run python -m gencube.mech build"
        assert public.part(path.stem).mechanical.mass.value > 0
    design = configure(public, EXAMPLES / "ref-3u-gc-a.yaml")
    mass = {row["designator"]: row["mass_g"] for row in design.report["budgets"]["mass"]["parts"]}
    assert mass["end-adapter"] == 45.8 and mass["end-adapter-fixed"] == 45.9 and mass["mid-tie"] == 24.0
    assert not {"end-adapter", "end-adapter-fixed", "mid-tie"} & set(design.report["budgets"]["mass"]["unknown_mass"])
