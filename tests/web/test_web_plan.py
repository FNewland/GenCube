"""The "Modes and links" page: the mode table, the harness, the radio plan and the ground stations are edited as
whole tables, in the work folder only; a value that did not change keeps its note; a bad row writes nothing."""

from __future__ import annotations

import pytest

pytest.importorskip("starlette")
pytest.importorskip("httpx")
pytest.importorskip("jinja2")

from tests.web.test_web_build import SOURCE, WORKED, app, client, make_copy, mission_file  # noqa: E402,F401


def post(app, client, key, what, **data):
    r = client.post(f"/m/{key}/plan/{what}", data={"token": app.state.gencube.token, **data})
    assert r.status_code == 303
    return r.headers["location"]


def mode_form(raw, **changes):
    form = {"initial_mode": raw["operations"].get("initial_mode") or ""}
    units = [p["designator"] for p in raw["parts"]] + ["payload"]
    for n, (mid, m) in enumerate(raw["operations"]["modes"].items()):
        form.update({f"mode_{n}_was": mid, f"mode_{n}_id": mid, f"mode_{n}_name_en": m["name"]["en"], f"mode_{n}_name_fr": m["name"]["fr"],
                     f"mode_{n}_duty": str(m["duty"]["value"])})
        for u in units:
            v = (m.get("power_w") or {}).get(u)
            form[f"power_{n}_{u}"] = "" if v is None else str(v["value"])
    form.update(changes)
    return form


def test_page_shows_the_tables_and_an_example_is_read_only(app, client):
    before = SOURCE.read_bytes()
    page = client.get(f"/m/{WORKED}/plan")
    assert page.status_code == 200 and "Mode table" in page.text and 'name="power_0_obc"' in page.text and "Make a copy I can edit" in page.text
    assert "Save mode table" not in page.text
    assert "err=" in post(app, client, WORKED, "harness", h_0_id="W9", h_0_from="obc", h_0_to="radio")
    assert SOURCE.read_bytes() == before
    assert client.get(f"/m/{WORKED}/plan", params={"lang": "fr"}).text.count("Table des modes") >= 1


def test_mode_table_keeps_unchanged_notes_and_takes_changes(app, client):
    key = make_copy(app, client)
    raw = mission_file(app, key)
    n_modes = len(raw["operations"]["modes"])
    form = mode_form(raw, power_1_obc="1.25", **{f"mode_{n_modes}_id": "Downlink 2", f"mode_{n_modes}_name_en": "Second downlink",
                                                 f"mode_{n_modes}_duty": "0", f"power_{n_modes}_radio": "4"})
    assert "msg=" in post(app, client, key, "modes", **form)
    new = mission_file(app, key)["operations"]["modes"]
    assert list(new)[:n_modes] == list(raw["operations"]["modes"]) and "downlink_2" in new
    assert new["safe"]["power_w"]["obc"] == raw["operations"]["modes"]["safe"]["power_w"]["obc"]        # untouched: note kept
    changed = new["nominal"]["power_w"]["obc"]
    assert changed["value"] == 1.25 and changed["confidence"] == "assumed" and "web form" in changed["note"]
    assert new["downlink_2"]["power_w"] == {"radio": {"value": 4, "unit": "W", "confidence": "assumed", "note": changed["note"]}}
    assert new["downlink_2"]["name"] == {"en": "Second downlink", "fr": "Second downlink"}
    # remove it again, and rename nothing
    raw2 = mission_file(app, key)
    form = mode_form(raw2, **{f"mode_{n_modes}_remove": "1"})
    post(app, client, key, "modes", **form)
    assert "downlink_2" not in mission_file(app, key)["operations"]["modes"]
    assert client.get(f"/m/{key}/analysis").status_code == 200


def test_bad_mode_rows_write_nothing(app, client):
    key = make_copy(app, client)
    path = app.state.gencube.registry.get(key).path
    before = path.read_bytes()
    raw = mission_file(app, key)
    assert "err=" in post(app, client, key, "modes", **mode_form(raw, mode_0_duty="1.4"))
    assert "err=" in post(app, client, key, "modes", **mode_form(raw, mode_1_id="safe"))
    assert "err=" in post(app, client, key, "modes", **mode_form(raw, power_0_obc="abc"))
    assert path.read_bytes() == before


def test_harness_radio_plan_and_stations(app, client):
    key = make_copy(app, client)
    assert "msg=" in post(app, client, key, "harness", h_0_id="W1", h_0_from="obc", h_0_to="payload", h_0_port_class="P3", h_0_note="CAN",
                           h_1_id="W2", h_1_from="obc", h_1_to="payload", h_1_remove="1", h_2_id="W7", h_2_from="eps.out1", h_2_to="radio", h_3_id="")
    assert [(h["id"], h["from"], h["to"]) for h in mission_file(app, key)["harness"]] == [("W1", "obc", "payload"), ("W7", "eps.out1", "radio")]
    assert "err=" in post(app, client, key, "harness", h_0_id="W1", h_0_from="nope", h_0_to="radio")
    assert "err=" in post(app, client, key, "harness", h_0_id="W1", h_0_from="obc", h_0_to="radio", h_1_id="W1", h_1_from="obc", h_1_to="eps")
    assert len(mission_file(app, key)["harness"]) == 2

    assert "msg=" in post(app, client, key, "radio", r_0_id="ttc", r_0_radio="radio", r_0_direction="both", r_0_band="UHF", r_0_service="amateur-satellite",
                           r_0_frequency_mhz="437.2", r_0_bandwidth_khz="25", r_0_status="requested", r_1_id="")
    link = mission_file(app, key)["radio_plan"]
    assert len(link) == 1 and link[0]["frequency_mhz"]["value"] == 437.2 and link[0]["frequency_mhz"]["confidence"] == "assumed"
    assert link[0]["status"] == "requested" and link[0]["service"] == "amateur-satellite"
    assert "err=" in post(app, client, key, "radio", r_0_id="x", r_0_radio="ghost", r_0_direction="both")

    assert "msg=" in post(app, client, key, "stations", g_0_name="Ottawa", g_0_latitude_deg="45.42", g_0_longitude_deg="-75.68", g_0_altitude_m="70",
                           g_0_bands="UHF; S", g_0_operator="uOttawa", g_1_name="")
    assert mission_file(app, key)["ground_stations"] == [{"name": "Ottawa", "latitude_deg": 45.42, "longitude_deg": -75.68, "altitude_m": 70,
                                                           "bands": ["UHF", "S"], "operator": "uOttawa"}]
    assert "err=" in post(app, client, key, "stations", g_0_name="Bad", g_0_latitude_deg="123")
    for page in ("/plan", "/spectrum", "/regulatory", "/findings"):
        assert client.get(f"/m/{key}{page}").status_code == 200
    assert client.post(f"/m/{key}/plan/nope", data={"token": app.state.gencube.token}).status_code == 404
