"""Tests of the frequency search: allocations, emission designators, importers, store, search, CLI."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import pytest

from gencube.core.errors import GencubeError
from gencube.regulatory import load_all, load_filings
from gencube.regulatory.i18n import notice
from gencube.spectrum.allocations import load_allocations
from gencube.spectrum.cli import main
from gencube.spectrum.emission import EmissionError, designator, format_bandwidth, formulas, necessary_bandwidth, parse_bandwidth
from gencube.spectrum.i18n import LANGS, catalogue
from gencube.spectrum.importers import ImportProblem, load_formats, read_iaru, read_ised, read_itu, read_satnogs
from gencube.spectrum.links import TAGS, fields_filled
from gencube.spectrum.search import search
from gencube.spectrum.store import OccupancyStore

REPO = Path(__file__).resolve().parents[2]
S = REPO / "data" / "spectrum" / "samples"
EX = REPO / "examples" / "regulatory"
TODAY = date(2026, 12, 15)


def ctx3(**kw):
    return load_all(EX / "mission_3u_eo.yaml", EX / "organisation_example.yaml", EX / "inputs_3u_eo.yaml", today=TODAY, root=REPO, **kw)


def ctx1():
    return load_all(EX / "mission_1u_amateur.yaml", EX / "organisation_example.yaml", EX / "inputs_1u_amateur.yaml", today=TODAY, root=REPO)


def occupancy():
    return (read_satnogs(S / "satnogs_transmitters_SYNTHETIC.json", satellites=S / "satnogs_satellites_SYNTHETIC.json")
            + read_ised(S / "ised_tafl_satellite_SYNTHETIC.csv", root=REPO) + read_itu(S / "itu_space_explorer_SYNTHETIC.csv", root=REPO)
            + read_iaru(S / "iaru_SYNTHETIC.csv"))


def test_i18n_parity():
    en, fr = catalogue("en"), catalogue("fr")
    assert set(en) == set(fr)
    for key in en:
        assert sorted(re.findall(r"\{(\w+)\}", en[key])) == sorted(re.findall(r"\{(\w+)\}", fr[key])), key


def test_allocations_table():
    table = load_allocations(REPO)
    assert {r.band for r in table.rows} >= {"VHF", "UHF", "S", "X"}
    assert {r.service for r in table.rows} == {"space_operation", "space_research", "earth_exploration_satellite", "amateur_satellite"}
    for r in table.rows:
        assert r.low_mhz < r.high_mhz and r.status in ("primary", "secondary", "footnote")
        assert r.confidence in ("confirmed", "assumed") and r.source in table.raw["sources"]
        assert r.routes
    assert [r.id for r in table.at(436.5)] == ["uhf-435-438-amsat"]
    assert table.by_id("uhf-435-438-amsat").confidence == "confirmed"
    assert {r.id for r in table.rows if "sdm" in r.routes} == {"vhf-137025-138-sdm", "vhf-148-1499-sdm"}
    assert table.raw["canada"]["status"] == "unknown" and set(table.raw["canada"]["note"]) == set(LANGS)
    assert table.by_id("s-2200-2290-eess").pending == "s-band-framework"
    assert table.by_id("x-8025-8400-eess").serves("downlink") and not table.by_id("x-8025-8400-eess").serves("uplink")


def test_emission_designator():
    # the worked example of Rec. ITU-R SM.1138-3: 100 Bd, D = 85 Hz gives 304 Hz
    worked = necessary_bandwidth("2FSK", 100, deviation_hz=85, root=REPO)
    assert worked.bandwidth_hz == pytest.approx(304) and worked.designator == "304HF1D" and worked.confidence == "confirmed"
    gmsk = necessary_bandwidth("gmsk", 9600, root=REPO)
    assert gmsk.designator == "15K4F1D" and gmsk.confidence == "derived" and "SM.1138" in gmsk.source
    assert designator("QPSK", 1e6, coding_rate=0.5, root=REPO) == "2M00G1D"
    assert necessary_bandwidth("BPSK", 9600, root=REPO).confidence == "assumed"
    assert set(gmsk.note) == set(LANGS)
    for hz, code in ((304, "304H"), (12500, "12K5"), (2400, "2K40"), (1.25e6, "1M25"), (180500, "181K"), (999600, "1M00"), (25.3, "25H3"), (16000, "16K0")):
        assert format_bandwidth(hz) == code
        assert parse_bandwidth(code) >= hz * 0.999
    assert all(len(format_bandwidth(v)) == 4 for v in (1, 9.99, 10, 99.9, 100, 999, 1000, 5e9))
    for args, kw in ((("2FSK", 1200), {}), (("NOPE", 1200), {}), (("GMSK", None), {}), (("GMSK", 9600), {"coding_rate": 2})):
        with pytest.raises(EmissionError):
            necessary_bandwidth(*args, root=REPO, **kw)
    assert formulas(REPO)["formulas"]["psk"]["confidence"] == "assumed"


def test_importers_on_synthetic_samples():
    sat = read_satnogs(S / "satnogs_transmitters_SYNTHETIC.json", satellites=S / "satnogs_satellites_SYNTHETIC.json")
    assert len(sat) == 5 and sat[0].name == "SYNTHETIC-SAT-A" and sat[0].low_mhz == pytest.approx(436.5) and sat[0].direction == "downlink"
    assert {o.direction for o in sat if o.name == "SYNTHETIC-SAT-B"} == {"uplink", "downlink"}
    assert read_satnogs(S / "satnogs_transmitters_SYNTHETIC.json")[0].name == "NORAD 99901"
    tafl = read_ised(S / "ised_tafl_satellite_SYNTHETIC.csv", root=REPO)
    assert len(tafl) == 3 and tafl[0].low_mhz == pytest.approx(449.9875) and tafl[0].reference == "0000001"
    assert all("LICENSEE" not in (o.detail or "") + o.name for o in tafl)  # the licensee name is not kept
    site = read_ised(S / "ised_site_extract_SYNTHETIC.csv", root=REPO)
    assert site[0].low_mhz == 2200.0 and site[0].high_mhz == 2290.0 and site[0].name == "SYNTHETIC SITE THREE"
    itu = read_itu(S / "itu_space_explorer_SYNTHETIC.csv", root=REPO)
    assert len(itu) == 3 and itu[0].direction == "downlink" and itu[0].detail == "9K60G1D"
    assert [o.name for o in read_iaru(S / "iaru_list_SYNTHETIC.html")] == ["SYNTHETIC-AMSAT-1 Invented University", "SYNTHETIC-AMSAT-3 Invented Radio Club"]
    assert read_iaru(S / "iaru_list_SYNTHETIC.html")[0].status == "coordinated" and read_iaru(S / "iaru_list_SYNTHETIC.html")[0].low_mhz is None
    detail = read_iaru(S / "iaru_detail_SYNTHETIC.html")
    assert [(o.low_mhz, o.direction) for o in detail] == [(436.95, "downlink"), (145.88, "uplink")] and detail[0].name == "SYNTHETIC-AMSAT-3"
    assert len(read_iaru(S / "iaru_SYNTHETIC.csv")) == 3


def test_importer_errors_and_column_mapping(tmp_path):
    bad = tmp_path / "x.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(ImportProblem):
        read_satnogs(bad)
    odd = tmp_path / "odd.csv"
    odd.write_text("Network;Lower;Upper\nSYNTHETIC-Z;2210;2212\n", encoding="utf-8")
    with pytest.raises(ImportProblem):
        read_itu(odd, root=REPO)
    got = read_itu(odd, columns={"name": "Network", "low_mhz": "Lower", "high_mhz": "Upper"}, root=REPO)
    assert got[0].name == "SYNTHETIC-Z" and got[0].high_mhz == 2212.0


def test_samples_are_marked_synthetic_and_terms_recorded():
    for path in S.iterdir():
        if path.name != "README.md":
            assert "SYNTHETIC" in path.name and "SYNTHETIC" in path.read_text(encoding="utf-8")
    sources = load_formats(REPO)["sources"]
    assert sources["itu"]["redistribute"] == "never" and "permission" in sources["itu"]["licence"]
    assert "CC BY-SA 4.0" in sources["satnogs"]["licence"] and sources["iaru"]["redistribute"] == "never"


def test_store_is_private(tmp_path):
    with pytest.raises(GencubeError):
        OccupancyStore(REPO / "data" / "private_store_here", REPO)
    store = OccupancyStore(tmp_path, REPO)
    assert all(v is None for v in store.info().values())
    path = store.save("itu", read_itu(S / "itu_space_explorer_SYNTHETIC.csv", root=REPO), "itu_space_explorer_SYNTHETIC.csv", today=TODAY)
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert doc["redistribute"] == "never" and doc["imported"] == "2026-12-15" and path.parent == tmp_path / "spectrum"
    assert store.info()["itu"]["records"] == 3 and len(store.load()) == 3


def test_search_non_amateur():
    report = search(ctx3(), occupancy(), root=REPO)
    assert report.route == "developmental"
    tm = report.candidates["tm-down"]
    assert tm[0].row.id == "uhf-401-402-so" and tm[0].holds_request and tm[0].fits and tm[0].on_channel == 1
    assert tm[0].counts == {"satnogs": 1, "itu": 1}
    assert all(c.row.service != "amateur_satellite" for cs in report.candidates.values() for c in cs)
    assert all("sdm" not in c.row.routes for cs in report.candidates.values() for c in cs)
    data = [c.row.id for c in report.candidates["data-down"]]
    assert data == ["s-2200-2290-eess", "x-8025-8400-eess"]
    assert all(c.row.direction == "earth_to_space" for c in report.candidates["tc-up"])
    assert report.sdm_possible is True
    for lang in LANGS:
        text = report.to_markdown(lang)
        assert notice(lang) in text
    en = report.to_markdown("en")
    assert "What this search cannot see" in en and "crowd-sourced" in en and "Canadian Table of Frequency Allocations was not read" in en
    out = report.as_dict("en")
    assert out["links"]["data-down"]["write_choice_to"]["frequency"] == "mission.radio_plan[data-down].frequency_mhz"
    assert any(f["filing"] == "ised-space-station" and f["takes"] == "frequency" for f in out["fills_fields"])
    assert not any(f["filing"] == "iaru-coordination" for f in out["fills_fields"])
    assert len(out["cannot_see"]) >= 12


def test_search_amateur_and_sdm_and_blind_spots():
    report = search(ctx1(), occupancy(), root=REPO)
    assert report.route == "amateur"
    assert [c.row.id for c in report.candidates["up"]][0] == "vhf-144-146-amsat"
    down = report.candidates["down"][0]
    assert down.row.id == "uhf-435-438-amsat" and down.counts == {"satnogs": 2, "itu": 1, "iaru": 2}
    assert any(f["filing"] == "iaru-coordination" for f in report.fields("fr"))
    sdm = search(ctx3(variant="res32_sdm"), [], root=REPO)
    assert "vhf-137025-138-sdm" in [c.row.id for c in sdm.candidates["tm-down"]]
    assert sum("No " in b for b in sdm.blind_spots("en")[:4]) == 4  # nothing imported: said for each source
    wide = ctx1()
    wide.computed["links"]["down"]["bandwidth_khz"] = 5000.0
    assert search(wide, [], root=REPO).candidates["down"][0].fits is False


def test_links_to_filing_fields():
    fields = fields_filled(None, "en", REPO)
    assert {f["takes"] for f in fields} <= set(TAGS) and len(fields) > 20
    known = {f"{filing.id}:{g.id}.{f.id}" for filing in load_filings(REPO).values() for g, f in filing.all_fields()}
    assert all(f"{f['filing']}:{f['field']}" in known for f in fields)
    assert {f["filing"] for f in fields} >= {"ised-space-station", "ised-earth-station", "itu-filing", "iaru-coordination"}


def test_cli(tmp_path, capsys):
    assert main(["emission", "GMSK", "9600", "--root", str(REPO)]) == 0
    out = capsys.readouterr().out
    assert "15K4F1D" in out and "SM.1138" in out and notice("en") in out
    assert main(["--lang", "fr", "emission", "2FSK", "1200", "--root", str(REPO)]) == 2
    assert "deviation_hz" in capsys.readouterr().err
    assert main(["allocations", "--band", "UHF", "--root", str(REPO)]) == 0
    out = capsys.readouterr().out
    assert "435-438" in out and "8025" not in out and notice("en") in out
    private = str(tmp_path / "private")
    assert main(["import", "satnogs", str(S / "satnogs_transmitters_SYNTHETIC.json"), "--satellites", str(S / "satnogs_satellites_SYNTHETIC.json"), "--private", private, "--root", str(REPO)]) == 0
    assert main(["import", "itu", str(S / "itu_space_explorer_SYNTHETIC.csv"), "--private", private, "--root", str(REPO)]) == 0
    assert "not redistributed" in capsys.readouterr().out
    assert main(["sources", "--private", private, "--root", str(REPO)]) == 0
    assert "nothing imported" in capsys.readouterr().out
    base = [str(EX / "mission_3u_eo.yaml"), "--org", str(EX / "organisation_example.yaml"), "--inputs", str(EX / "inputs_3u_eo.yaml"), "--root", str(REPO)]
    assert main(["search", *base, "--private", private, "-o", str(tmp_path / "s.md")]) == 0
    text = (tmp_path / "s.md").read_text(encoding="utf-8")
    assert "SYNTHETIC-NET-1" in text and "No ISED extract is imported" in text
    assert main(["search", *base, "--use", f"ised={S / 'ised_tafl_satellite_SYNTHETIC.csv'}", "--format", "yaml"]) == 0
    assert "SYNTHETIC-SAT-X" in capsys.readouterr().out
    # --today fixes the date shown for a file read with --use, so the output does not change from one day to the next
    use = ["--use", f"satnogs={S / 'satnogs_transmitters_SYNTHETIC.json'}"]
    assert main(["search", *base, *use, "--today", "2026-01-02"]) == 0
    first = capsys.readouterr().out
    assert "imported on 2026-01-02" in first
    assert main(["search", *base, *use, "--today", "2026-01-02"]) == 0
    assert capsys.readouterr().out == first
    assert main(["fields", "--root", str(REPO)]) == 0
