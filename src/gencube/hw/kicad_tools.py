"""Open the generated KiCad files with whatever KiCad tools the machine has, and record what was run.

Nothing here makes a design correct. The generated boards carry placeholder footprints and no tracks, so a
design-rule run can only show that the file loads and how many connections are still to be routed.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

_PCBNEW_SCRIPT = r'''
import json, sys
import pcbnew
out = {"kicad": pcbnew.Version()}
board = pcbnew.LoadBoard(sys.argv[1])
out["footprints"] = len(board.GetFootprints())
out["pads"] = len(board.GetPads())
out["nets"] = board.GetNetCount() - 1
out["tracks"] = len(board.GetTracks())
box = board.GetBoardEdgesBoundingBox()
out["outline_mm"] = [round(pcbnew.ToMM(box.GetWidth()), 3), round(pcbnew.ToMM(box.GetHeight()), 3)]
try:
    ok = pcbnew.WriteDRCReport(board, sys.argv[2], pcbnew.EDA_UNITS_MILLIMETRES, True)
    out["drc_ran"] = bool(ok)
except Exception as exc:
    out["drc_ran"] = False
    out["drc_error"] = str(exc)
print("RESULT " + json.dumps(out))
'''


def kicad_cli() -> str | None:
    return shutil.which("kicad-cli")


def pcbnew_python() -> str | None:
    """A Python interpreter that can import pcbnew, or None."""
    for exe in ("/usr/bin/python3", shutil.which("python3") or ""):
        if not exe or not Path(exe).exists():
            continue
        try:
            done = subprocess.run([exe, "-c", "import pcbnew; print(pcbnew.Version())"], capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if done.returncode == 0:
            return exe
    return None


def inspect_board(pcb: Path, python: str | None = None) -> dict:
    """Load one .kicad_pcb in pcbnew, run the design-rule report, and count what it says."""
    python = python or pcbnew_python()
    if python is None:
        return {"loaded": False, "reason": "no Python with pcbnew"}
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "drc.rpt"
        done = subprocess.run([python, "-c", _PCBNEW_SCRIPT, str(pcb), str(report)], capture_output=True, text=True, timeout=600)
        line = next((l for l in done.stdout.splitlines() if l.startswith("RESULT ")), None)
        if line is None:
            return {"loaded": False, "reason": (done.stderr or done.stdout).strip()[-400:]}
        out = json.loads(line[7:])
        out["loaded"] = True
        if report.exists():
            text = report.read_text(encoding="utf-8", errors="replace")
            for key, marker in (("drc_violations", "** Found"), ("drc_unconnected", "** Found")):
                pass
            found = [l for l in text.splitlines() if l.startswith("** Found")]
            numbers = [int("".join(ch for ch in l.split("Found", 1)[1].split()[0] if ch.isdigit()) or 0) for l in found]
            labels = ["drc_violations", "drc_unconnected", "drc_footprint_errors"]
            for label, number in zip(labels, numbers):
                out[label] = number
            kinds: dict[str, int] = {}
            for l in text.splitlines():
                if l.startswith("[") and "]:" in l:
                    kinds[l[1:l.index("]")]] = kinds.get(l[1:l.index("]")], 0) + 1
            out["drc_kinds"] = kinds
        return out


def export_svg(pcb: Path, target: Path) -> bool:
    cli = kicad_cli()
    if cli is None:
        return False
    done = subprocess.run([cli, "pcb", "export", "svg", "--layers", "F.Cu,B.Cu,Edge.Cuts,Cmts.User,F.SilkS", "-o", str(target), str(pcb)],
                          capture_output=True, text=True, timeout=600)
    return done.returncode == 0 and target.exists()


def run_kicad_checks(generated: Path) -> str:
    """Inspect every generated board and write ``KICAD_TOOL_RUN.md`` beside them. Returns the report text."""
    cli = kicad_cli()
    python = pcbnew_python()
    version = ""
    if cli:
        version = subprocess.run([cli, "version"], capture_output=True, text=True).stdout.strip()
    lines = ["# KiCad tool run on the generated board files", "",
             "Unbuilt, unverified, not for flight. The boards below carry placeholder footprints and no tracks.",
             "The run shows that each file loads and what a design-rule run reports on an unrouted placement. It is not a design-rule pass.",
             "No schematic exists yet, so no electrical-rule check was run.", "",
             f"- kicad-cli: {cli or 'not found'} {version}", f"- Python with pcbnew: {python or 'not found'}", ""]
    if python:
        lines += ["| Board | Loads | Footprints | Pads | Nets | Tracks | Outline (mm) | Rule violations reported | Unconnected items | Layer picture plotted by kicad-cli |", "|---|---|---|---|---|---|---|---|---|---|"]
    for pcb in sorted(generated.glob("*/kicad/*.kicad_pcb")):
        svg_ok = False
        if cli:      # the picture only shows that kicad-cli can plot the file; it is large, so it is not kept
            with tempfile.TemporaryDirectory() as tmp:
                svg_ok = export_svg(pcb, Path(tmp) / "layers.svg")
        if python:
            r = inspect_board(pcb, python)
            if r.get("loaded"):
                lines.append(f"| {pcb.stem} | yes | {r['footprints']} | {r['pads']} | {r['nets']} | {r['tracks']} | {r['outline_mm'][0]} x {r['outline_mm'][1]} | "
                             f"{r.get('drc_violations', 'not run')} | {r.get('drc_unconnected', 'not run')} | {'yes' if svg_ok else 'no'} |")
                if r.get("drc_kinds"):
                    lines.append(f"| | | | | | | | kinds: {', '.join(f'{k} {v}' for k, v in sorted(r['drc_kinds'].items()))} | | |")
            else:
                lines.append(f"| {pcb.stem} | no: {r.get('reason', '')} | | | | | | | | |")
    text = "\n".join(lines) + "\n"
    (generated / "KICAD_TOOL_RUN.md").write_text(text, encoding="utf-8")
    return text
