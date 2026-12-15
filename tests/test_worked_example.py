"""Worked example examples/worked/3u-teaching: the commands of RUN.md give the committed outputs, byte for byte."""

import io
import re
import runpy
import shlex
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from gencube.cli import main

REPO = Path(__file__).resolve().parents[1]
EX = REPO / "examples" / "worked" / "3u-teaching"
TOOL = ["python3", "-m", "gencube.cli"]


def command_block(path: Path) -> list[str]:
    """Lines of the one ```sh block of a RUN file."""
    blocks = re.findall(r"```sh\n(.*?)```", path.read_text(encoding="utf-8"), flags=re.S)
    assert len(blocks) == 1, f"{path.name}: expected one sh block"
    return blocks[0].splitlines()


def run_block(lines: list[str], out_dir: Path) -> list[tuple[str, int, int]]:
    """Run the block as a shell would, with OUT set to ``out_dir``. Returns (line, exit status, expected status) per command."""
    env: dict[str, str] = {}
    results = []
    for line in lines:
        expected = re.search(r"#\s*exit\s+(\d+)\s*$", line)
        words = [re.sub(r"\$(\w+)", lambda m: env[m.group(1)], w) for w in shlex.split(line, comments=True)]
        if not words:
            continue
        if len(words) == 1 and re.fullmatch(r"\w+=.*", words[0]):
            name, value = words[0].split("=", 1)
            env[name] = str(out_dir) if name == "OUT" else value
            continue
        if words[:2] == ["mkdir", "-p"]:
            for folder in words[2:]:
                Path(folder).mkdir(parents=True, exist_ok=True)
            continue
        target = None
        if ">" in words:
            target, words = Path(words[words.index(">") + 1]), words[:words.index(">")]
        text = io.StringIO()
        with redirect_stdout(text), redirect_stderr(io.StringIO()):
            if words[:3] == TOOL:
                code = main(words[3:])
            else:                                   # a helper script of the example folder
                assert words[0] == "python3" and words[1].endswith(".py"), line
                argv, sys.argv = sys.argv, words[1:]
                try:
                    runpy.run_path(words[1], run_name="__main__")
                    code = 0
                except SystemExit as stop:
                    code = int(stop.code or 0)
                finally:
                    sys.argv = argv
        if target is not None:
            target.write_text(text.getvalue(), encoding="utf-8")
        results.append((line, code, int(expected.group(1)) if expected else 0))
    return results


def files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def test_committed_outputs_of_the_worked_example_are_current(tmp_path, monkeypatch):
    monkeypatch.chdir(REPO)                         # RUN.md is written for the root of the repository
    monkeypatch.delenv("GENCUBE_PRIVATE", raising=False)
    lines = command_block(EX / "RUN.md")
    for line, code, expected in run_block(lines, tmp_path / "out"):
        assert code == expected, f"exit status {code}, RUN.md says {expected}: {line}"
    fresh, committed = files(tmp_path / "out"), files(EX / "out")
    assert sorted(fresh) == sorted(committed), "files differ from examples/worked/3u-teaching/out: run the commands of RUN.md again"
    for name in fresh:
        assert fresh[name] == committed[name], f"{name}: run the commands of RUN.md again and commit out/"
    # the French guide gives the same commands; only its comments are translated
    def bare(block: list[str]) -> list[str]:
        return [x for x in block if x.strip() and not x.startswith("#")]

    assert bare(command_block(EX / "RUN.fr.md")) == bare(lines)
    # what the example is built on: public tier only, stand-ins flagged, synthetic sample data named as such
    design = (EX / "out/design/worked-3u-teaching.design.en.md").read_text(encoding="utf-8")
    assert "public-tier data only" in design and "INCOMPLETE" in design
    for lang in ("en", "fr"):
        assert "stand_in: true" in (EX / f"out/fsw/{lang}/units.yaml").read_text(encoding="utf-8")
        assert "incomplete: true" in (EX / f"out/fsw/{lang}/report.yaml").read_text(encoding="utf-8")
        assert "SYNTHETIC" in (EX / f"out/spectrum/search.SYNTHETIC-sample-data.{lang}.md").read_text(encoding="utf-8")
