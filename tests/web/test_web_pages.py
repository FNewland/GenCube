"""Page tests of the web interface on the worked 3U example and on the 6U reference mission (public tier), in English
and French, with the rules that bind the interface: an unknown is never shown as a pass, private values stay out of
the pages when the private store is not in use, and the interface serves this computer only unless told otherwise."""

from __future__ import annotations

import re
import string
from datetime import date
from pathlib import Path

import pytest
import yaml

pytest.importorskip("starlette")
pytest.importorskip("httpx")
pytest.importorskip("jinja2")
pytest.importorskip("numpy")

from starlette.testclient import TestClient  # noqa: E402

from gencube.web import md, status as S  # noqa: E402
from gencube.web.app import MISSION_PAGES, create_app  # noqa: E402
from gencube.web.chain import STAGES, mech_status  # noqa: E402
from gencube.web.cli import is_local, main as web_main, plan  # noqa: E402
from gencube.web.text import t  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
WEB = REPO / "src" / "gencube" / "web"
WORKED, REFERENCE = "worked-3u-teaching", "ref-6u-gc-b"
TODAY = date(2026, 12, 15)
SENTINEL = "ZZ9-PRIVATE-SENTINEL"     # a made-up signal name; stands for a value read from a vendor document


def mission_paths(key: str) -> list[str]:
    extra = ["documents/mass_budget/view", "documents/design_report/view", "regulatory/index/view", "regulatory/debris-assessment/view"]
    return [f"/m/{key}" + ("" if page == "overview" else f"/{page}") for page in MISSION_PAGES] + [f"/m/{key}/{e}" for e in extra]


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    return create_app(root=REPO, private=None, workdir=tmp_path_factory.mktemp("work"), today=TODAY, default_mission=WORKED)


@pytest.fixture(scope="module")
def shared_client(app):
    return TestClient(app)


@pytest.fixture
def client(shared_client):
    shared_client.cookies.clear()       # each test starts without a remembered language or mission
    return shared_client


def token(app) -> str:
    return app.state.gencube.token


# ---- every page, both missions, both languages -------------------------------------------------------

@pytest.mark.parametrize("key", [WORKED, REFERENCE])
@pytest.mark.parametrize("lang", ["en", "fr"])
def test_every_mission_page_renders(client, key, lang):
    for path in mission_paths(key):
        r = client.get(path, params={"lang": lang})
        assert r.status_code == 200, path
        assert f'<html lang="{lang}">' in r.text, path
        assert t("base.analysis_only", lang) in r.text.replace("&#39;", "'"), path     # the analysis-only statement is on every page
        assert "Traceback" not in r.text


@pytest.mark.parametrize("lang", ["en", "fr"])
def test_start_catalogue_and_part_pages(client, lang):
    start = client.get("/", params={"lang": lang})
    assert start.status_code == 200 and WORKED in start.text and REFERENCE in start.text
    assert start.text.count('class="strip-cell') == len(STAGES)          # the status strip of the whole chain
    assert client.get("/missions/new", params={"lang": lang}).status_code == 200
    cat = client.get("/catalogue", params={"lang": lang})
    assert cat.status_code == 200 and "acubesat.obc-adcs.v2-5" in cat.text
    part = client.get("/catalogue/isispace.iceps2-ieps-compact-eps", params={"lang": lang})
    assert part.status_code == 200
    assert t("part.private_off", lang).split(",")[0][:30] in part.text.replace("&#39;", "'")   # no define form without the private store
    assert "ISIS-ICEPS2" in part.text                                   # the define-or-upload list names the vendor document


def test_key_values_of_the_worked_example(client):
    get = lambda page: client.get(f"/m/{WORKED}/{page}", params={"lang": "en"}).text   # noqa: E731
    backbone = get("backbone")
    assert "86.8 mm" in backbone and "320.5 mm" in backbone and "113.7 mm" in backbone and "H2-45" in backbone and "<svg" in backbone
    assert "tie proposed at 41.1 mm" in backbone
    adapters = get("adapters")
    assert "1872" in adapters and "1835" in adapters and "gc-blank-computer" in adapters and "bom.csv" in adapters
    mech = get("mechanical")
    assert "-0.59" in mech and "41.1 mm" in mech
    analysis = get("analysis")
    for value in ("3.30 W", "3.47 W", "3.99 a", "5.00 a", "14.65 %", "6.50 dB", "-41.14 degC"):
        assert value in analysis, value
    assert analysis.count("<svg") == 2 and "disposal limit, 5 years" in analysis
    docs = get("documents")
    assert docs.count("/file.yaml") == 15                                # 14 documents and the design report
    reg = get("regulatory")
    assert "Developmental licence" in reg and "2028-06-13" in reg and "D11" in reg and "213" in reg
    spectrum = get("spectrum")
    assert "15K4F1D" in spectrum and "2M00G1D" in spectrum and spectrum.count("SYNTHETIC") >= 3
    fsw = get("fsw")
    assert "0x2A" in fsw and "synthetic.cmd-eps" in fsw and "STAND-IN UNIT RECORDS" in fsw and "0x01010001" in fsw
    findings = get("findings")
    assert "77 item(s) to define or upload" in findings and "does not meet" in findings and "cannot be checked" in findings


def test_key_values_of_the_reference_mission(client):
    backbone = client.get(f"/m/{REFERENCE}/backbone").text
    assert "GC-B" in backbone and "Stack avionics" in backbone and "Stack power" in backbone and "366.0" in backbone
    assert client.get(f"/m/{REFERENCE}/fsw").text.count("no unit record") >= 1     # no bindings file: nothing is generated silently
    reg = client.get(f"/m/{REFERENCE}/regulatory").text
    assert "No regulatory inputs file" in reg


def test_french_pages_are_french(client):
    analysis = client.get(f"/m/{WORKED}/analysis", params={"lang": "fr"}).text
    assert "ne satisfait pas" in analysis and "3,99 a" in analysis and "3,30 W" in analysis and "activité solaire faible" in analysis
    assert "does not meet" not in analysis and "What is assumed" not in analysis
    findings = client.get(f"/m/{WORKED}/findings", params={"lang": "fr"}).text
    assert "Constats" in findings and "ne peut pas être vérifié" in findings and "Nothing open" not in findings
    overview = client.get(f"/m/{WORKED}", params={"lang": "fr"}).text
    assert "Épine dorsale et empilement" in overview and "Logiciel de vol" in overview
    # the switch offers the other language and keeps the page
    assert f'href="/m/{WORKED}?lang=en"' in overview


def test_language_is_remembered(app):
    c = TestClient(app)
    assert '<html lang="fr">' in c.get("/", params={"lang": "fr"}).text
    assert '<html lang="fr">' in c.get("/catalogue").text


# ---- an unknown is never shown as a pass -------------------------------------------------------------

def test_status_words_never_turn_missing_data_into_a_pass():
    assert S.worst([]) == S.NA and S.worst([S.MEETS, S.UNKNOWN]) == S.UNKNOWN and S.worst([S.MEETS, S.INFO]) == S.MEETS
    assert S.ANALYSIS["unknown"] == S.UNKNOWN and S.ANALYSIS["needs_analysis"] == S.UNCHECKABLE
    assert S.DEBRIS["unknown"] == S.UNCHECKABLE and S.HW_FINDING["incomplete"] == S.UNCHECKABLE
    assert S.FILING_FIELD["missing"] == S.UNKNOWN and S.GROUP_STATE["partial"] == S.UNKNOWN
    for code in ("adapter_unknown", "mass_lower_bound", "ground_unknown", "pullups_unsure", "battery_class_undecided", "no_modes", "design_incomplete"):
        assert S.configurator_finding(code, "warning") in (S.UNKNOWN, S.UNCHECKABLE), code
    assert len({S.ICON[s] for s in S.ORDER}) == len(S.ORDER)             # one symbol per word: colour is never the only signal

    class Result:
        ok, complete = True, False

    assert mech_status(Result()) == S.UNKNOWN                            # passing on assumed masses is not a pass


@pytest.mark.parametrize("key", [WORKED, REFERENCE])
def test_rows_agree_with_the_packages(app, key):
    chain = app.state.gencube.chain(key)
    results = chain.stage("analysis").data["results"]
    checks = [c for res in results.values() for c in res.checks]
    rows = [r for r in chain.stage("analysis").rows]
    assert sum(r.status == S.MEETS for r in rows) == sum(c.status == "ok" for c in checks)
    assert sum(r.status == S.UNKNOWN for r in rows) >= sum(c.status == "unknown" for c in checks)
    for stage in chain.stages():
        assert stage.error is None, (stage.name, stage.error)
        assert stage.status == S.worst(r.status for r in stage.rows)
    # a stack with a mass missing is unknown; an adapter build that could not be fully checked is not a pass
    for run, row in zip(chain.stage("mechanical").data["runs"], chain.stage("mechanical").rows):
        assert (row.status == S.MEETS) == (run["result"].ok and run["result"].complete)
    for build in chain.stage("electrical").data["builds"]:
        if build.get("result") is not None:
            assert (build["status"] == S.MEETS) == build["result"].verified
        else:
            assert build["status"] != S.MEETS


def test_pages_show_unknown_rows_without_a_pass_badge(client):
    for page in ("analysis", "mechanical", "regulatory", "fsw", "adapters"):
        html = client.get(f"/m/{WORKED}/{page}").text
        for row in re.findall(r"<tr>.*?</tr>", html, flags=re.S):
            if "st-unknown" in row or "st-uncheckable" in row:
                assert "st-meets" not in row, (page, row[:200])
    # the worked example has no stage that meets: its strip shows none
    strip = re.search(r'<ol class="strip".*?</ol>', client.get(f"/m/{WORKED}").text, flags=re.S).group(0)
    assert "st-meets" not in strip and strip.count("strip-cell") == len(STAGES)
    mech = client.get(f"/m/{WORKED}/mechanical").text
    assert "no recorded mass; a mass was assumed" in mech and "Computed on assumed board masses" in mech


def test_a_mission_with_missing_inputs_shows_them_as_unknown(app, client):
    form = {"token": token(app), "id": "web-test-bare", "name": "Bare test mission", "size": "1U", "profile": "GC-A", "orbit_type": "undecided", "language": "en",
            "designator_0": "obc", "part_0": "acubesat.obc-adcs.v2-5", "stack_0": "main", "designator_1": "radio", "part_1": "libre-space.satnogs-comms.v0-3", "stack_1": "main"}
    r = client.post("/missions/create", data=form, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/m/web-test-bare/build"
    stored = app.state.gencube.settings.workdir / "missions" / "web-test-bare" / "mission.yaml"
    assert stored.is_file() and not str(stored).startswith(str(REPO))
    assert yaml.safe_load(stored.read_text())["parts"][1] == {"designator": "radio", "part": "libre-space.satnogs-comms.v0-3", "stack": "main", "position": 2}
    chain = app.state.gencube.chain("web-test-bare")
    assert all(stage.status != S.MEETS for stage in chain.stages())
    analysis = client.get("/m/web-test-bare/analysis").text
    assert "No engineering file is set" in analysis and "st-unknown" in analysis
    assert "<svg" not in analysis and "The curve cannot be drawn" in analysis          # no chart is drawn from a missing mass
    assert client.get("/m/web-test-bare/findings").status_code == 200
    # an invalid form comes back with the reason and stores nothing
    bad = client.post("/missions/create", data={**form, "id": "web-test-bad", "size": "7U"}, follow_redirects=False)
    assert bad.status_code == 303 and bad.headers["location"].startswith("/missions/new?err=")
    assert not (app.state.gencube.settings.workdir / "missions" / "web-test-bad" / "mission.yaml").exists() or "web-test-bad" not in app.state.gencube.registry.entries


def test_mechanical_rerun_with_working_values(client):
    html = client.get(f"/m/{WORKED}/mechanical", params={"stack": "main", "masses": "184 80 200 90", "tie": "41.1"}).text
    assert "working mass given for this run" in html and "0.27" in html and "1 021 Hz" in html
    bad = client.get(f"/m/{WORKED}/mechanical", params={"stack": "main", "masses": "184 80"}).text
    assert "The values could not be used" in bad


# ---- downloads ---------------------------------------------------------------------------------------

def test_downloads(client):
    xtce = client.get(f"/m/{WORKED}/fsw/file/xtce")
    assert xtce.status_code == 200 and xtce.headers["content-type"].startswith("application/xml") and "SpaceSystem" in xtce.text
    assert "attachment" in xtce.headers["content-disposition"]
    fr = client.get(f"/m/{WORKED}/documents/mass_budget/file.fr.md")
    assert fr.status_code == 200 and "Bilan de masse" in fr.text
    en = (REPO / "examples" / "worked" / "3u-teaching" / "out" / "documents" / "mass_budget.en.md").read_text(encoding="utf-8")
    assert client.get(f"/m/{WORKED}/documents/mass_budget/file.en.md").text == en      # the same document as the command line writes
    assert yaml.safe_load(client.get(f"/m/{WORKED}/documents/mass_budget/file.yaml").text)["document"] == "mass_budget"
    assert yaml.safe_load(client.get(f"/m/{WORKED}/adapters/obc.yaml").text)["blank"] == "computer"
    assert client.get("/hw/gc-blank-computer/bom.csv").status_code == 200
    assert client.get("/hw/gc-blank-computer/drawing.svg").headers["content-type"].startswith("image/svg+xml")
    listing = client.get(f"/m/{WORKED}/findings.md", params={"lang": "fr"})
    assert listing.status_code == 200 and "# Constats" in listing.text and "| ne satisfait pas |" in listing.text
    filing = client.get(f"/m/{WORKED}/regulatory/ised-space-station/file.md")
    assert filing.status_code == 200 and filing.text.startswith("# ")
    for missing in ("/m/nope", f"/m/{WORKED}/documents/nope/view", f"/m/{WORKED}/fsw/file/../../secret", "/hw/nope/bom.csv", "/catalogue/nope"):
        assert client.get(missing).status_code == 404, missing


# ---- the two data tiers ------------------------------------------------------------------------------

def test_private_values_reach_the_pages_only_with_the_private_store(tmp_path, client):
    private = tmp_path / "private"
    part_id = "isispace.imtq-v2"                                         # a board of the worked example with no public pin table
    public_file = REPO / "catalogue" / "parts" / f"{part_id}.yaml"
    before = public_file.read_bytes()
    with_private = create_app(root=REPO, private=private, workdir=tmp_path / "work", today=TODAY)
    c = TestClient(with_private)
    page = c.get(f"/catalogue/{part_id}")
    assert page.status_code == 200 and "Store in the private store" in page.text
    overlay = {"schema": "gencube.part/1", "id": part_id, "provenance": {"source": {"title": "test fixture, not a vendor document"}, "confidence": "assumed"},
               "stack": {"type": "PC104-H1H2", "pins": {"H1-41": {"function": "I2C_A_SDA", "vendor_name": SENTINEL}, "H1-43": {"function": "I2C_A_SCL"}}}}
    refused = c.post(f"/catalogue/{part_id}/define", data={"token": "wrong", "yaml": yaml.safe_dump(overlay)}, follow_redirects=False)
    assert refused.status_code == 403 and not (private / "parts").exists()
    stored = c.post(f"/catalogue/{part_id}/define", data={"token": with_private.state.gencube.token, "yaml": yaml.safe_dump(overlay)}, follow_redirects=False)
    assert stored.status_code == 303 and "msg=" in stored.headers["location"]
    assert SENTINEL in (private / "parts" / f"{part_id}.yaml").read_text(encoding="utf-8")
    assert public_file.read_bytes() == before                           # nothing is written into the public tree
    shown = c.get(f"/catalogue/{part_id}").text
    assert SENTINEL in shown and "chip-private" in shown
    assert SENTINEL in c.get(f"/m/{WORKED}/documents/design_report/file.yaml").text or "private_data_used: true" in c.get(f"/m/{WORKED}/documents/design_report/file.yaml").text
    assert "Private store in use" in shown
    # the public-tier application, on the same repository, shows none of it on any page
    public = TestClient(create_app(root=REPO, private=None, workdir=tmp_path / "work-public", today=TODAY))
    for path in ["/", "/catalogue", f"/catalogue/{part_id}", *mission_paths(WORKED), f"/m/{WORKED}/documents/design_report/file.yaml", f"/m/{WORKED}/findings.md"]:
        r = public.get(path)
        assert r.status_code == 200 and SENTINEL not in r.text, path
    assert "Public data only" in public.get("/").text
    # without the private store nothing can be stored
    r = public.post(f"/catalogue/{part_id}/define", data={"token": public.app.state.gencube.token, "yaml": yaml.safe_dump(overlay)}, follow_redirects=False)
    assert r.status_code == 303 and "err=" in r.headers["location"]


def test_public_pages_hold_no_value_of_the_configured_private_store(client):
    """With a private store present on this machine, the public-tier pages must not carry its pin names."""
    import os

    root = os.environ.get("GENCUBE_PRIVATE")
    if not root or not (Path(root) / "parts").is_dir():
        pytest.skip("no private store configured")
    names = set()
    for path in (Path(root) / "parts").glob("*.yaml"):
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for pin in ((raw.get("stack") or {}).get("pins") or {}).values():
            name = (pin or {}).get("vendor_name")
            if isinstance(name, str) and len(name) >= 8:
                names.add(name)
    public_text = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "catalogue").rglob("*.yaml"))
    names = {n for n in names if n not in public_text}                   # a name the public catalogue also holds proves nothing
    pages = "\n".join(client.get(p).text for p in ["/catalogue", *mission_paths(WORKED), *mission_paths(REFERENCE)])
    assert not [n for n in names if n in pages]


# ---- local only --------------------------------------------------------------------------------------

def test_web_refuses_a_non_local_bind_without_the_flag(capsys):
    assert web_main(["--host", "0.0.0.0", "--public-only"]) == 2          # returns before any server starts
    err = capsys.readouterr().err
    assert "--allow-remote" in err and "0.0.0.0" in err
    from gencube.cli import main as gencube_main

    assert gencube_main(["--lang", "fr", "web", "--host", "192.168.1.20", "--public-only"]) == 2
    assert "ouverture de session" in capsys.readouterr().err
    assert is_local("127.0.0.1") and is_local("localhost") and is_local("::1") and not is_local("0.0.0.0") and not is_local("example.org")


def test_plan_of_the_command(tmp_path):
    from gencube.web.cli import build_parser

    cfg = plan(build_parser().parse_args(["--public-only", "--workdir", str(tmp_path)]))
    assert cfg["host"] == "127.0.0.1" and cfg["port"] > 0 and cfg["private"] is None and not cfg["allow_remote"]
    with pytest.raises(ValueError):
        plan(build_parser().parse_args(["--host", "0.0.0.0", "--public-only"]))
    cfg = plan(build_parser().parse_args(["--host", "0.0.0.0", "--allow-remote", "--port", "8123", "--private", str(tmp_path / "p")]))
    assert cfg["allow_remote"] and cfg["port"] == 8123 and cfg["private"] == tmp_path / "p"


def test_requests_for_another_host_are_refused(app, tmp_path):
    assert TestClient(app, base_url="http://evil.example").get("/").status_code == 403
    assert TestClient(app, base_url="http://127.0.0.1:8000").get("/").status_code == 200
    open_app = create_app(root=REPO, private=None, workdir=tmp_path, allow_remote=True)
    assert TestClient(open_app, base_url="http://lab-machine.example").get("/catalogue").status_code == 200


def test_forms_need_the_token_and_the_work_folder_stays_outside_the_repository(app, client):
    assert client.post("/missions/open", data={"path": str(REPO / "examples" / "mission_1u.yaml")}, follow_redirects=False).status_code == 403
    ok = client.post("/missions/open", data={"token": token(app), "path": str(REPO / "examples" / "mission_1u.yaml")}, follow_redirects=False)
    assert ok.status_code == 303 and ok.headers["location"] == "/m/example-1u"
    missing = client.post("/missions/open", data={"token": token(app), "path": "/nowhere/mission.yaml"}, follow_redirects=False)
    assert "err=" in missing.headers["location"]
    from gencube.core import GencubeError

    with pytest.raises(GencubeError):
        create_app(root=REPO, private=None, workdir=REPO / "docs" / "gui" / "work")


# ---- texts ---------------------------------------------------------------------------------------------

def fields(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_catalogue_parity_and_use():
    en, fr = t.catalogue("en"), t.catalogue("fr")
    assert sorted(set(en) ^ set(fr)) == []
    assert {k for k in en if fields(en[k]) != fields(fr[k])} == set()
    assert not [k for k in en if not en[k].strip() or not fr[k].strip()]
    assert not [k for k in en if not isinstance(k, str)]                 # a YAML key such as "on" would be read as a boolean
    code = "\n".join(p.read_text(encoding="utf-8") for p in [*WEB.glob("*.py"), *(WEB / "templates").glob("*.html")])
    used = set(re.findall(r"""\btr\(\s*'([a-z_.0-9]+)'\s*[,)]""", code)) | set(re.findall(r"""\b(?:t|both)\(\s*"([a-z_.0-9]+)"\s*[,)]""", code))
    used -= {k for k in used if k.startswith(("hw.", "timeline.", "route.", "debris.", "pack.", "search.", "title.", "status.ok", "cli.outside", "cli.limit", "cli.margin", "cli.statement", "cli.missing_tables"))}
    missing = sorted(k for k in used if not t.has(k, "en"))
    assert missing == []
    for prefix, names in (("status.", S.ORDER), ("status_help.", S.ORDER), ("stage.", STAGES), ("nav.", MISSION_PAGES)):
        for name in names:
            assert t.has(prefix + name, "en") and t.has(prefix + name, "fr"), prefix + name


def test_banned_words_are_not_in_the_texts():
    banned = ("crucial", "vital", "pivotal", "seamless", "leverage", "landscape", "foster", "underscore", "holistic", "nuanced", "myriad", "paramount", "genuinely", "truly", "robust")
    text = " ".join(t.catalogue("en").values()).lower()
    assert not [w for w in banned if re.search(rf"\b{w}", text)]


def test_markdown_reader_escapes_raw_html():
    html = md.to_html("# Title\n\n<script>alert(1)</script> and **bold** `x<y`\n\n| a | b |\n|---|---|\n| 1 | <b>2</b> |\n\n- item [link](https://example.org) [file](other.md)\n")
    assert "<script>" not in html and "&lt;script&gt;" in html and "<strong>bold</strong>" in html and "<code>x&lt;y</code>" in html
    assert "<td>&lt;b&gt;2&lt;/b&gt;</td>" in html and '<a href="https://example.org"' in html and "other.md" not in html
    assert html.startswith("<h2>Title</h2>")
