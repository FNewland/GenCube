"""Generated files, the parts library, the message catalogues and the documents."""

from __future__ import annotations

import csv
import io
import re
import shutil
import xml.etree.ElementTree as ET

import pytest
import yaml

from gencube.hw import export
from gencube.hw.cli import format_checks, main
from gencube.hw.check import check_board
from gencube.hw.i18n import catalogue, t
from gencube.hw.layout import height_budget, layout, link_refs

from .support import BENCH, BLANKS, HW, REPO, boards  # noqa: F401

DOCS = REPO / "docs" / "hardware" / "electrical"
# makers of spacecraft boards met in the research; none may be named in the hardware tree (component makers may)
VENDOR_WORDS = ["gomspace", "isispace", "isis ", "pumpkin", "endurosat", "clyde", "nanoavionics", "cubespace", "alen space",
                "satlab", "nanodock", "nanopower", "trxvu", "iobc", "cubecomputer", "p31u", "p60", "testdock", "desksat"]


def test_i18n_parity():
    en, fr = catalogue("en"), catalogue("fr")
    assert set(en) == set(fr)
    for key in en:
        assert set(re.findall(r"{(\w+)}", en[key])) == set(re.findall(r"{(\w+)}", fr[key])), key
    assert t("hw.status_line", "fr").startswith("Non fabriqué")


def test_every_finding_and_check_has_a_text(boards):
    en = catalogue("en")
    for (bid, profile), board in boards.items():
        for r in check_board(board):
            assert f"hw.check.{r.code}" in en
        assert "Unbuilt, unverified, not for flight" in format_checks(board, check_board(board), "en")
    source = (REPO / "src" / "gencube" / "hw" / "build.py").read_text(encoding="utf-8")
    for code in set(re.findall(r'add\("(\w+)", (?:ERROR|WARNING|INFO|INCOMPLETE)', source)):
        assert f"hw.build.{code}" in en, code
    for verdict in ("power_mismatch", "rail_on_signal", "signal_on_power"):
        assert f"hw.build.{verdict}" in en


@pytest.mark.parametrize("board_id", BLANKS + [BENCH])
def test_netlist_is_consistent(boards, board_id):
    board = boards[(board_id, "GC-A")]
    lay = layout(board)
    of_pad, by_net = export.pad_nets(board, lay)
    refs = [fp.ref for fp in lay.footprints]
    assert len(refs) == len(set(refs)), "reference designators are unique"
    assert len([fp for fp in lay.footprints if fp.kind == "link"]) == len(board.links)
    # two pads share a net exactly when the description joins them by copper
    sample = list(of_pad.items())[:400]
    node_of = {(fp.ref, pad.name): pad.node for fp in lay.footprints for pad in fp.pads}
    for pad, net in sample:
        assert board.hard_net(node_of[pad]) == net
    text = export.kicad_netlist(board, lay)
    assert text.count("(net (code") == len(by_net) and text.count("(comp (ref") == len(lay.footprints)
    assert text.count("(") == text.count(")")
    rows = list(csv.DictReader(io.StringIO(export.links_csv(board))))
    assert len(rows) == len(board.links) and {r["as_delivered"] for r in rows} <= {"open", "closed"}
    assert rows[0]["ref"] == link_refs(board)[rows[0]["link"]]


@pytest.mark.parametrize("board_id", BLANKS + [BENCH])
def test_kicad_board_file(boards, board_id, tmp_path):
    board = boards[(board_id, "GC-A")]
    text = export.kicad_pcb(board)
    assert text.count("(") == text.count(")")
    assert "UNBUILT, UNVERIFIED, NOT FOR FLIGHT" in text and "CERN-OHL-P-2.0" in text
    assert text.count("(footprint ") >= len(board.links)
    kiutils = pytest.importorskip("kiutils.board")
    path = tmp_path / f"{board_id}.kicad_pcb"
    path.write_text(text, encoding="utf-8")
    parsed = kiutils.Board.from_file(str(path))
    lay = layout(board)
    holes = 4 if board.kind == "adapter_blank" else 0
    assert len(parsed.footprints) == len(lay.footprints) + holes
    stack = next(fp for fp in parsed.footprints if "STACK" in fp.libId)
    assert len(stack.pads) == 104
    if board.kind == "adapter_blank":
        # outline and hole pattern of the profile, y axis turned for KiCad
        ox, oy = export.KICAD_ORIGIN
        w, h = board.profile.mechanical.outline_mm
        got = sorted((round(fp.position.X - ox, 3), round(h - (fp.position.Y - oy), 3)) for fp in parsed.footprints if "HOLE" in fp.libId)
        assert got == sorted((hole.x, hole.y) for hole in board.profile.mechanical.holes)
        rect = next(g for g in parsed.graphicItems if getattr(g, "layer", "") == "Edge.Cuts")
        assert round(rect.end.X - rect.start.X, 3) == w and round(abs(rect.end.Y - rect.start.Y), 3) == h
        pad1 = next(p for p in stack.pads if p.number == "H1-1")
        assert (round(stack.position.X + pad1.position.X - ox, 3), round(h - (stack.position.Y + pad1.position.Y - oy), 3)) == (13.97, 83.185)


def test_kicad_tools_load_a_generated_board(boards, tmp_path):
    from gencube.hw import kicad_tools

    python = kicad_tools.pcbnew_python()
    if python is None:
        pytest.skip("no Python with pcbnew on this machine")
    board = boards[("gc-blank-load", "GC-A")]
    path = tmp_path / "b.kicad_pcb"
    path.write_text(export.kicad_pcb(board), encoding="utf-8")
    info = kicad_tools.inspect_board(path, python)
    assert info["loaded"] and info["footprints"] == len(layout(board).footprints) + 4
    assert info["outline_mm"][0] == pytest.approx(90.17, abs=0.2) and info["tracks"] == 0


@pytest.mark.parametrize("board_id", BLANKS + [BENCH])
@pytest.mark.parametrize("lang", ["en", "fr"])
def test_drawing_is_wellformed_and_dimensioned(boards, board_id, lang):
    board = boards[(board_id, "GC-A")]
    svg = export.svg_drawing(board, lang=lang)
    ET.fromstring(svg)
    assert t("hw.status_line", lang) in svg
    if board.kind == "adapter_blank":
        for text in ("90.17 mm", "95.89 mm", "(5.08, 5.08) d3.2", "(82.55, 90.805) d3.2", "H1-1 (13.97, 83.185)"):
            assert text in svg
    else:
        assert "395 mm" in svg and svg.count("H1-1 (13.97, 83.185)") == 6


def test_parts_library_and_bom(boards):
    lib = export.parts_library()
    for key, part in lib.items():
        assert part["status"] in ("confirmed", "to_be_confirmed"), key
        assert set(part["description"]) == {"en", "fr"}, key
        if part["status"] == "confirmed":
            assert str(part.get("datasheet", "")).startswith("https://"), key
        if "open_question" in part:
            assert set(part["open_question"]) == {"en", "fr"}, key
    for (bid, profile), board in boards.items():
        rows = export.bom(board)
        assert all(r["part"] in lib for r in rows), "every part key on a board is in the library"
        text = export.bom_csv(board)
        assert "to_be_confirmed" in text
    blank = {r["part"]: r for r in export.bom(boards[("gc-blank-load", "GC-A")])}
    assert blank["stack_socket_smt"]["qty"] == 2 and blank["stack_header_smt"]["qty"] == 2
    assert blank["sj_open"]["qty"] == 0 and blank["sj_open"]["positions"] > 1800     # positions, nothing to buy
    assert blank["link_power_closed"]["qty"] == 14                                   # six rail pins and one ground pin, two links each
    bench = {r["part"]: r for r in export.bom(boards[(BENCH, "GC-A")])}
    assert bench["stack_socket_tht"]["qty"] == 12 and bench["efuse"]["qty"] == 18 and bench["current_monitor_3ch"]["qty"] == 6


def test_height_budget(boards):
    budget = height_budget(boards[("gc-blank-load", "GC-A")])
    assert budget["lower_insertion_ok"] and not budget["all_values_known"]
    assert budget["pitch_with_blank_mm"] == pytest.approx(11.05 + 2.5 + 1.6 + 8.5 + 3.35 + 1.6)
    assert budget["extra_over_pitch_mm"]["15.0"] == pytest.approx(13.6)


def test_generated_files_in_the_repository_are_current(boards, tmp_path):
    generated = HW / "generated"
    if not generated.exists():
        pytest.skip("generated files not written yet")
    for bid in BLANKS + [BENCH]:
        board = boards[(bid, "GC-A")]
        for suffix, text in ((".links.csv", export.links_csv(board)), (".nets.csv", export.nets_csv(board)), (".bom.csv", export.bom_csv(board)),
                             (".net", export.kicad_netlist(board))):
            same = (generated / bid / f"{bid}{suffix}").read_text(encoding="utf-8") == text      # a bool: no diff of a large file
            assert same, f"{bid}{suffix}: run python -m gencube.hw generate"
        same = (generated / bid / "kicad" / f"{bid}.kicad_pcb").read_text(encoding="utf-8") == export.kicad_pcb(board)
        assert same, f"{bid}.kicad_pcb: run python -m gencube.hw generate"


def test_cli_commands(capsys, tmp_path):
    assert main(["boards"]) == 0
    assert main(["--lang", "fr", "check", "gc-blank-power", "--profile", "GC-B"]) == 2   # defect D16: no check fails, two hazards are not addressed; 2 is "not a pass"
    assert main(["height", "gc-blank-computer"]) == 0
    assert main(["generate", "-o", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "gc-bench-mb" in out and "conforme" in out and "28.6" in out
    assert len(list(tmp_path.rglob("*.kicad_pcb"))) == 4 and len(list(tmp_path.rglob("*.svg"))) == 8


def test_register_adds_the_hw_command():
    import argparse

    from gencube.hw.cli import register

    parser = argparse.ArgumentParser()
    register(parser.add_subparsers(dest="command"), "fr")
    args = parser.parse_args(["hw", "check", "gc-blank-load"])
    assert args.hw_command == "check" and callable(args.func)


def _tree_text():
    paths = [p for base in (HW, DOCS, REPO / "src" / "gencube" / "hw", REPO / "examples" / "hw") if base.exists()
             for p in base.rglob("*") if p.is_file() and p.suffix in (".yaml", ".md", ".py", ".csv", ".svg", ".net", ".txt")]
    return {p: p.read_text(encoding="utf-8", errors="replace") for p in paths}


def test_no_spacecraft_vendor_is_named_in_the_hardware_tree():
    for path, text in _tree_text().items():
        low = text.lower()
        for word in VENDOR_WORDS:
            assert not re.search(rf"\b{re.escape(word.strip())}\b", low), f"{path} names {word!r}"


def test_board_files_carry_schema_provenance_and_status():
    for path in (HW / "boards").glob("*.yaml"):
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert raw["schema"] == "gencube.hw.board/1"
        if not raw.get("extends"):
            assert raw["provenance"]["confidence"] and raw["provenance"]["source"]["title"]
            assert raw["status"]["flight"] is False
    parts = yaml.safe_load((HW / "parts" / "candidates.yaml").read_text(encoding="utf-8"))
    assert parts["schema"] == "gencube.hw.parts/1" and parts["provenance"]["confidence"]


def test_documents_exist_in_both_languages_and_state_the_status():
    if not DOCS.exists():
        pytest.skip("documents not written yet")
    en = sorted(p.name for p in DOCS.glob("*.md") if not p.name.endswith(".fr.md"))
    fr = sorted(p.name.replace(".fr.md", ".md") for p in DOCS.glob("*.fr.md"))
    assert en == fr and len(en) >= 6
    for path in DOCS.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        marker = "non vérifié" if path.name.endswith(".fr.md") else "unverified"
        assert marker in text.lower()[:1500], f"{path.name} does not state the status near its top"
        pair = path.with_name(path.name.replace(".fr.md", ".md") if path.name.endswith(".fr.md") else path.name.replace(".md", ".fr.md"))
        assert len(re.findall(r"^#+ ", text, re.M)) == len(re.findall(r"^#+ ", pair.read_text(encoding="utf-8"), re.M)), f"{path.name}: headings differ from {pair.name}"
    for word in ("crucial", "vital", "pivotal", "seamless", "leverage", "landscape", "foster", "underscore", "holistic", "nuanced", "myriad", "paramount", "genuinely", "truly"):
        for path in DOCS.glob("*.md"):
            assert not re.search(rf"\b{word}", path.read_text(encoding="utf-8").lower()), f"{path.name}: {word}"
