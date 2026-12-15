"""Loader overlay, tier isolation and reference resolution."""

import os

import pytest

from gencube.core import Catalogue, PrivateStore, RefError, TierError, apply_options, assert_public, dump_model, private_values, read_yaml
from gencube.core.io import deep_merge
from gencube.core.vocab import Tier

from conftest import REPO, board

SECRET_NAME = "SECRET_VENDOR_NET_7731"


def _pair(sandbox):
    sandbox.public(board("acme.eps", "eps", mechanical={"mass": {"value": 100, "unit": "g", "confidence": "confirmed"}}))
    sandbox.private(
        "acme.eps",
        {
            "stack": {"pins": {"H1-41": {"function": "I2C_A_SDA", "vendor_name": SECRET_NAME, "confidence": "extracted"}}},
            "mechanical": {"height_above_mm": 7.5},
            "completeness": {"pins": {"status": "partial"}},
        },
    )
    return sandbox.cat()


def test_deep_merge_field_by_field():
    touched = set()
    out = deep_merge({"a": {"x": 1, "y": 2}, "b": [1, 2]}, {"a": {"y": 3, "z": None}, "b": [9]}, "", touched)
    assert out == {"a": {"x": 1, "y": 3}, "b": [9]}
    assert touched == {"a.y", "a.z", "b"}


def test_overlay_keeps_public_fields_and_marks_tiers(sandbox):
    cat = _pair(sandbox)
    loaded = cat.load("part", "acme.eps")
    part = loaded.model
    assert part.mechanical.mass.value == 100 and part.mechanical.mass.tier == Tier.public
    assert part.mechanical.mass.confidence == "confirmed"
    assert part.mechanical.height_above_mm.value == 7.5 and part.mechanical.height_above_mm.tier == Tier.private
    pin = part.stack.pins["H1-41"]
    assert pin.tier == Tier.private and pin.confidence == "extracted" and pin.vendor_name == SECRET_NAME
    assert loaded.is_private("stack.pins") and not loaded.is_private("mechanical.mass")
    assert part.completeness.pins.status == "partial"
    # the public view of the same record has no private field
    public = sandbox.cat(use_private=False).part("acme.eps")
    assert public.stack.pins == {} and public.mechanical.height_above_mm is None
    assert private_values(public) == []


def test_private_only_record_is_wholly_private(sandbox):
    sandbox.private("acme.radio", {k: v for k, v in board("acme.radio", "uhf_radio", pins={"H1-1": {"function": "CAN_A_L"}}).items() if k not in ("schema", "id")})
    cat = sandbox.cat()
    part = cat.part("acme.radio")
    assert part.provenance.tier == Tier.private and part.stack.pins["H1-1"].tier == Tier.private
    assert "acme.radio" in cat.ids("part") and "acme.radio" not in cat.public_ids("part")
    assert "acme.radio" not in sandbox.cat(use_private=False).ids("part")


def test_private_store_inside_repository_is_refused(sandbox, monkeypatch):
    with pytest.raises(TierError) as err:
        PrivateStore(sandbox.root / "private", sandbox.root)
    assert err.value.key == "error.private_in_repo"
    with pytest.raises(TierError):
        Catalogue(root=sandbox.root, private=sandbox.root / "catalogue" / "secret")
    monkeypatch.setenv("GENCUBE_PRIVATE", str(sandbox.root / "hidden"))
    with pytest.raises(TierError):
        Catalogue(root=sandbox.root)
    link = sandbox.root.parent / "link"
    os.symlink(sandbox.root, link)
    with pytest.raises(TierError):
        PrivateStore(link / "p", sandbox.root)


def test_private_store_cannot_write_outside_itself(sandbox):
    store = PrivateStore(sandbox.private_dir, sandbox.root)
    with pytest.raises(TierError):
        store._guard(sandbox.root / "catalogue" / "parts" / "x.yaml")
    with pytest.raises(TierError) as err:
        store._guard(sandbox.private_dir.parent / "elsewhere.yaml")
    assert err.value.key == "error.private_escape"


def test_no_private_value_can_be_written_under_the_repository(sandbox):
    """The tier isolation proof: every write path into the repository refuses private values."""
    cat = _pair(sandbox)
    merged = cat.part("acme.eps")
    # 1. the public writer refuses the merged record
    with pytest.raises(TierError) as err:
        cat.write_public("part", merged)
    assert err.value.key == "error.private_in_public_write"
    with pytest.raises(TierError):
        assert_public(merged)
    # 2. a copy of the record is refused too, because the values themselves carry the tier
    with pytest.raises(TierError):
        cat.write_public("part", merged.model_copy(deep=True))
    with pytest.raises(TierError):
        cat.write_public("part", apply_options(merged, {}).model_copy(update={"id": "acme.copy"}))
    # 3. private uploads land in the private store only
    cat.write_private_overlay("part", "acme.eps", {"thermal": {"operating": {"min": -40, "max": 85}}})
    assert (sandbox.private_dir / "parts" / "acme.eps.yaml").is_file()
    # 4. after all of that the repository tree holds none of the private values
    text = sandbox.repo_files_text()
    assert SECRET_NAME not in text and "7.5" not in text and "-40" not in text
    assert sorted(p.name for p in (sandbox.root / "catalogue" / "parts").iterdir()) == ["acme.eps.yaml"]


def test_public_file_may_not_declare_private_values(sandbox):
    sandbox.public(board("acme.leak", mechanical={"mass": {"value": 1, "tier": "private"}}))
    with pytest.raises(TierError) as err:
        sandbox.cat().part("acme.leak")
    assert err.value.key == "error.private_mark_in_public"


def test_public_record_can_be_written(sandbox):
    cat = sandbox.cat()
    sandbox.public(board("acme.open", pins={"H2-29": {"function": "GND"}}))
    part = cat.part("acme.open")
    path = cat.write_public("part", part.model_copy(update={"id": "acme.open2"}))
    assert "tier" not in path.read_text()
    assert cat.part("acme.open2").stack.pins["H2-29"].tier == Tier.public


def test_repository_catalogue_holds_no_private_marks_and_no_vendor_pin_tables(public_cat):
    for part_id in public_cat.public_ids("part"):
        part = public_cat.part(part_id)  # raises TierError if a file marks a value private
        assert private_values(part) == []
        if not part.open_hardware:
            assert part.stack.pins == {}, f"{part_id}: a commercial part must not carry a pin table in the repository"
            assert all(not c.pins for c in part.connectors.values())
            assert part.completeness.pins.status == "missing" and part.completeness.pins.needs_upload
        else:
            assert part.licence, f"{part_id}: an open-hardware record states its licence"


def test_gitignore_keeps_private_material_out(repo):
    text = (repo / ".gitignore").read_text()
    for pattern in ("private/", "*.pdf", "__pycache__/", ".venv/"):
        assert pattern in text


# -- references -----------------------------------------------------------------

def test_reference_keeps_provenance(sandbox):
    sandbox.public(board("acme.src", mechanical={"mass": {"value": 42, "unit": "g", "confidence": "confirmed", "source": {"title": "DS-1", "rev": "B", "page": 3}}}))
    sandbox.public(board("acme.user", mechanical={"mass": {"ref": "part:acme.src#mechanical.mass"}, "size_mm": {"ref": "profile:GC-A#mechanical.outline_mm"}}))
    cat = sandbox.cat()
    part = cat.part("acme.user")
    mass = part.mechanical.mass
    assert (mass.value, mass.unit, mass.confidence) == (42, "g", "confirmed")
    assert mass.source.title == "DS-1" and mass.source.page == 3 and mass.ref == "part:acme.src#mechanical.mass"
    assert part.mechanical.size_mm.value == [90.17, 95.89] and part.mechanical.size_mm.confidence == "confirmed"
    # a reference is written back as a reference, not as a copy of the value
    assert dump_model(part)["mechanical"]["mass"] == {"ref": "part:acme.src#mechanical.mass"}


def test_reference_to_a_range_and_to_a_default_provenance(sandbox):
    sandbox.public(board("acme.user", power={"supplies": [{"name": "bus", "voltage": {"ref": "profile:GC-A#electrical.rails.VBAT"}, "current_max": {"ref": "profile:GC-A#electrical.pin_current_max"}}]}))
    supply = sandbox.cat().part("acme.user").power.supplies[0]
    assert (supply.voltage.min, supply.voltage.max) == (6.0, 8.4)
    assert supply.voltage.source.title.startswith("GenCube build brief")  # inherited from the profile default
    assert supply.current_max.value == 2.0 and supply.current_max.confidence == "assumed"


def test_reference_to_private_value_stays_private(sandbox):
    _pair(sandbox)
    sandbox.public(board("acme.user", mechanical={"height_above_mm": {"ref": "part:acme.eps#mechanical.height_above_mm"}}))
    cat = sandbox.cat()
    loaded = cat.load("part", "acme.user")
    assert loaded.model.mechanical.height_above_mm.value == 7.5
    assert loaded.model.mechanical.height_above_mm.tier == Tier.private
    assert loaded.is_private("mechanical.height_above_mm")
    # without the private store the reference cannot be followed, and says so
    with pytest.raises(RefError):
        sandbox.cat(use_private=False).part("acme.user")


def test_reference_errors(sandbox):
    sandbox.public(board("acme.a", mechanical={"mass": {"ref": "part:acme.b#mechanical.mass"}}))
    sandbox.public(board("acme.b", mechanical={"mass": {"ref": "part:acme.a#mechanical.mass"}}))
    sandbox.public(board("acme.c", mechanical={"mass": {"ref": "part:acme.missing#mechanical.mass"}}))
    sandbox.public(board("acme.d", mechanical={"mass": {"ref": "profile:GC-A#electrical.no_such_field"}}))
    sandbox.public(board("acme.e", mechanical={"mass": {"ref": "nonsense"}}))
    sandbox.public(board("acme.f", mechanical={"mass": {"ref": "profile:GC-A#electrical"}}))
    cat = sandbox.cat()
    for part_id, key in [("acme.a", "error.ref_cycle"), ("acme.c", "error.ref_target"), ("acme.d", "error.ref_path"), ("acme.e", "error.ref_syntax"), ("acme.f", "error.ref_not_value")]:
        with pytest.raises(RefError) as err:
            cat.part(part_id)
        assert err.value.key == key, part_id


def test_example_mission_reference(public_cat):
    mission = public_cat.load_file(REPO / "examples" / "mission_3u.yaml")
    assert mission.payload.mass.value == public_cat.contract("3u-gc-a").mass_max.value
    assert mission.payload.mass.confidence == "assumed" and mission.payload.mass.ref


# -- options --------------------------------------------------------------------

def test_options_change_pins_and_addresses(sandbox):
    record = board(
        "acme.opt",
        pins={"H1-41": {"function": "I2C_A_SDA"}, "H1-43": {"function": "I2C_A_SCL"}},
        buses=[{"type": "i2c", "instance": "A", "address": 0x20}],
        options={
            "i2c_pins": {
                "default": "main",
                "choices": {
                    "main": {},
                    "alternate": {"patch": {"stack": {"pins": {"H1-41": None, "H1-43": None, "H1-23": {"function": "I2C_B_SDA"}, "H1-21": {"function": "I2C_B_SCL"}}}, "buses": [{"type": "i2c", "instance": "B", "address": 0x21}]}},
                },
            }
        },
    )
    sandbox.public(record)
    part = sandbox.cat().part("acme.opt")
    assert set(apply_options(part).stack.pins) == {"H1-41", "H1-43"}
    alt = apply_options(part, {"i2c_pins": "alternate"})
    assert set(alt.stack.pins) == {"H1-23", "H1-21"} and alt.buses[0].address.value == 0x21 and alt.buses[0].instance == "B"
    assert alt.stack.pins["H1-23"].tier == Tier.public
    from gencube.core import DataError

    with pytest.raises(DataError):
        apply_options(part, {"i2c_pins": "nope"})
    with pytest.raises(DataError):
        apply_options(part, {"nope": "x"})
