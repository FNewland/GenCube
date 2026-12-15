"""Cross-package checks added after the independent review of 15 December 2026."""

import io
from contextlib import redirect_stdout

import yaml

from gencube.cli import main
from gencube.mech.mission import stack_names
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
EX = REPO / "examples" / "configurator"


def _run(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = main(argv)
    return code, buf.getvalue()


def test_size_tables_agree_on_rail_length():
    sizes = yaml.safe_load((REPO / "data/envelope/inputs/sizes.yaml").read_text(encoding="utf-8"))["sizes"]
    assert sizes["3U"]["box_mm"][2] == 340.5
    assert sizes["6U"]["box_mm"][2] == 366.0 and sizes["12U"]["box_mm"][2] == 366.0


def test_mech_checks_every_stack_of_a_mission():
    mission = str(EX / "ref-6u-gc-b.yaml")
    names = stack_names(mission, root=REPO)
    assert len(names) == 3
    _, text = _run(["mech", "check-stack", mission, "--root", str(REPO)])
    assert text.count("Stack check") == 3


def test_configurator_adapters_reach_the_hardware_builder(tmp_path):
    """A proposed adapter build names no connector the blank lacks, and a supply pin without a voltage is never a clean pass."""
    code, _ = _run(["--public-only", "configurator", "design", str(EX / "ref-1u-gc-a.yaml"), "-o", str(tmp_path), "--adapters"])
    assert code == 0
    builds = sorted((tmp_path / "adapters").glob("*.yaml"))
    assert builds
    for build in builds:
        _, text = _run(["hw", "build", "--public-only", str(build)])
        assert "J-P" not in text
    _, text = _run(["hw", "build", "--public-only", str(next(b for b in builds if "satnogs" in b.name))])
    assert "gives no voltage" in text and "incomplete" in text
