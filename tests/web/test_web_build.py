"""The build page: a mission is edited in the work folder only, a catalogue part is tried through the configurator
before it is chosen, a part with a conflict can still be chosen, and a check with no data is never shown as a fit."""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest
import yaml

pytest.importorskip("starlette")
pytest.importorskip("httpx")
pytest.importorskip("jinja2")

from starlette.testclient import TestClient  # noqa: E402

from gencube.web import builder as B  # noqa: E402
from gencube.web import status as S  # noqa: E402
from gencube.web.app import create_app  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
WORKED = "worked-3u-teaching"
SOURCE = REPO / "examples" / "worked" / "3u-teaching" / "mission.yaml"


@pytest.fixture()
def app(tmp_path):
    return create_app(root=REPO, private=None, workdir=tmp_path / "work", today=date(2026, 12, 15), default_mission=WORKED)


@pytest.fixture()
def client(app):
    return TestClient(app, follow_redirects=False)


def make_copy(app, client) -> str:
    r = client.post(f"/m/{WORKED}/build/copy", data={"token": app.state.gencube.token})
    assert r.status_code == 303
    return re.search(r"/m/([^/]+)/build", r.headers["location"]).group(1)


def post(app, client, key, path, **data):
    r = client.post(f"/m/{key}/build/{path}", data={"token": app.state.gencube.token, **data})
    assert r.status_code == 303
    return r.headers["location"]


def mission_file(app, key) -> dict:
    return yaml.safe_load(app.state.gencube.registry.get(key).path.read_text(encoding="utf-8"))


def catalogue(app):
    state = app.state.gencube
    return state.settings.catalogue(), state.parts()


def test_an_example_is_read_only_and_its_file_is_never_written(app, client):
    before = SOURCE.read_bytes()
    page = client.get(f"/m/{WORKED}/build")
    assert page.status_code == 200 and "Make a copy I can edit" in page.text
    assert "Save mission and orbit" not in page.text
    for path, data in (("mission", {"name": "x", "size": "3U", "profile": "GC-A"}), ("payload", {"payload_name": ""}), ("part", {"action": "remove", "designator": "obc"})):
        assert "err=" in post(app, client, WORKED, path, **data)
    assert SOURCE.read_bytes() == before


def test_a_form_without_the_token_is_refused(app, client):
    assert client.post(f"/m/{WORKED}/build/copy", data={"token": "wrong"}).status_code == 403


def test_copy_then_edit_mission_orbit_and_payload(app, client):
    key = make_copy(app, client)
    assert app.state.gencube.registry.get(key).path.is_relative_to(app.state.gencube.settings.workdir)
    assert "msg=" in post(app, client, key, "mission", name="My 3U", size="3U", profile="GC-A", orbit_type="sso", altitude_km="500", ltan="10:30", lifetime_years="1")
    raw = mission_file(app, key)
    assert raw["identity"]["name"] == "My 3U" and raw["orbit"]["altitude_km"]["value"] == 500
    assert raw["orbit"]["altitude_km"]["confidence"] == "assumed"                      # a number typed in the form is not a justified value
    assert raw["orbit"]["ltan"] == "10:30"
    assert "msg=" in post(app, client, key, "payload", payload_name="Camera", contract="3u-gc-a", mass_g="900", volume_x="90", volume_y="96", volume_z="120",
                           power_P5V="2.5", data_interfaces=["P3", "P8"], thermal_class="T1")
    kept = mission_file(app, key)["payload"]["mass"]
    assert kept["value"] == 900 and "Allocation" in kept["note"]                       # an unchanged value keeps its note
    assert mission_file(app, key)["payload"]["data_interfaces"] == ["P3", "P8"]


def test_a_payload_over_its_contract_is_saved_and_shown_as_a_conflict(app, client):
    key = make_copy(app, client)
    post(app, client, key, "payload", payload_name="Camera", contract="3u-gc-a", mass_g="2500", volume_x="90", volume_y="96", volume_z="120", power_P5V="2.5",
         data_interfaces=["P3", "P8"], thermal_class="T1")
    assert mission_file(app, key)["payload"]["mass"]["value"] == 2500
    page = client.get(f"/m/{key}/build").text
    assert "does not meet" in page and "2500" in page and "Contract limit" in page


def test_invalid_input_writes_nothing(app, client):
    key = make_copy(app, client)
    before = app.state.gencube.registry.get(key).path.read_bytes()
    assert "err=" in post(app, client, key, "mission", name="x", size="4U", profile="NOPE", altitude_km="abc")
    assert "err=" in post(app, client, key, "part", action="add", part="no.such.part")
    assert "err=" in post(app, client, key, "part", action="remove", designator="nope")
    assert app.state.gencube.registry.get(key).path.read_bytes() == before


def test_add_replace_move_and_remove_a_part(app, client):
    key = make_copy(app, client)
    post(app, client, key, "part", action="add", part="spacelab.obdh2", designator="obc-b")
    parts = {p["designator"]: p for p in mission_file(app, key)["parts"]}
    assert parts["obc-b"]["stack"] == "main" and parts["obc-b"]["position"] == 5         # a stack board goes on top of the stack
    post(app, client, key, "part", action="up", designator="obc-b")
    parts = {p["designator"]: p for p in mission_file(app, key)["parts"]}
    assert parts["obc-b"]["position"] == 4 and parts["radio"]["position"] == 5
    post(app, client, key, "part", action="replace", designator="obc", part="spacelab.obdh2")
    assert {p["designator"]: p for p in mission_file(app, key)["parts"]}["obc"]["part"] == "spacelab.obdh2"
    where = post(app, client, key, "part", action="remove", designator="mtq")
    raw = mission_file(app, key)
    assert "mtq" not in [p["designator"] for p in raw["parts"]]
    assert all("mtq" not in (m.get("power_w") or {}) for m in raw["operations"]["modes"].values()) and "mode" in where   # what referred to it went too
    assert sorted(p["position"] for p in raw["parts"] if p.get("stack")) == [1, 2, 3, 4]
    for page in ("", "/build", "/backbone", "/findings"):
        assert client.get(f"/m/{key}{page}").status_code == 200


def test_candidates_are_tried_through_the_configurator(app):
    cat, rows = catalogue(app)
    raw = B.read_raw(SOURCE)
    base = B.run(cat, raw)
    trials = B.try_parts(cat, raw, base, rows, dict(B.FUNCTIONS)["computer"], replace="obc")
    assert trials[0].current and trials[0].part_id == "acubesat.obc-adcs.v2-5"            # the part in the design now is listed first, untried
    assert len(trials) == sum(1 for r in rows if r["category"] in ("obc", "carrier_board"))
    for trial in trials[1:]:
        design = B.run(cat, B.replace_part(raw, "obc", cat.part(trial.part_id)))
        new, cleared = B.difference(base, design)
        assert [line["code"] for line in trial.new] == [n.code for n in new] and len(trial.cleared) == len(cleared)
        if not trial.complete:
            assert trial.status != S.MEETS, trial.part_id                                # an incomplete record is never shown as a fit
    order = [B.RANK[x.status] for x in trials[1:]]
    assert order == sorted(order)                                                      # best first


def test_a_part_with_a_conflict_is_flagged_and_can_still_be_selected(app, client):
    cat, _ = catalogue(app)
    raw = B.read_raw(SOURCE)
    base = B.run(cat, raw)
    second, name = B.add_part(raw, cat.part("spacelab.obdh2"), "obc-b", stack="b")      # a second stack is an error on profile GC-A
    new, _ = B.difference(base, B.run(cat, second))
    assert "several_stacks_gc_a" in [n.code for n in new] and S.worst(B._line(n)["status"] for n in new) == S.FAILS
    key = make_copy(app, client)
    assert "msg=" in post(app, client, key, "part", action="add", part="spacelab.obdh2", designator="obc-b", stack="b")   # it is saved all the same
    assert "obc-b" in [p["designator"] for p in mission_file(app, key)["parts"]]
    page = client.get(f"/m/{key}/build").text
    assert "does not meet" in page


def test_difference_counts_by_code_and_unit():
    class Note:
        def __init__(self, code, part=None, severity="warning"):
            self.code, self.part, self.severity = code, part, severity

    class Design:
        def __init__(self, *notes):
            self.notes = list(notes)

    base = Design(Note("cog_over"), Note("mass_lower_bound"), Note("height_ok", severity="info"))
    trial = Design(Note("cog_over"), Note("cog_over"), Note("i2c_clash", "obc", "error"))
    new, cleared = B.difference(base, trial)
    assert [(n.code, n.part) for n in new] == [("cog_over", None), ("i2c_clash", "obc")]
    assert [n.code for n in cleared] == ["mass_lower_bound"]


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_candidate_page_in_both_languages(app, client, lang):
    key = make_copy(app, client)
    page = client.get(f"/m/{key}/build", params={"function": "power", "lang": lang})
    assert page.status_code == 200 and f'<html lang="{lang}">' in page.text
    assert ("Select anyway" if lang == "en" else "Choisir quand même") in page.text
    assert "Traceback" not in page.text


def test_a_new_mission_opens_on_the_build_page(app, client):
    r = client.post("/missions/create", data={"token": app.state.gencube.token, "id": "my-1u", "name": "My 1U", "size": "1U", "profile": "GC-A", "orbit_type": "sso"})
    assert r.status_code == 303 and r.headers["location"].endswith("/m/my-1u/build")
    page = client.get("/m/my-1u/build")
    assert page.status_code == 200 and "No parts yet" in page.text and "Save mission and orbit" in page.text
