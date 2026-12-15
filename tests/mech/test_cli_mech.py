"""Command line of gencube.mech in both languages."""

from pathlib import Path

import pytest

from gencube.mech.cli import main, register

REPO = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("lang,marker", [("en", "not for flight"), ("fr", "pas pour le vol")])
@pytest.mark.parametrize("command", [["bolt"], ["envelope"], ["pitch"], ["thermal"], ["board", "--mass", "100"]])
def test_commands_print_the_status(capsys, lang, marker, command):
    assert main(["--lang", lang, *command]) == 0
    assert marker in capsys.readouterr().out


def test_check_stack_exit_codes(capsys):
    assert main(["check-stack", "--masses", "40,40", "--size", "1U"]) == 0
    assert "inside the pre-analysed envelope" in capsys.readouterr().out
    assert main(["--lang", "fr", "check-stack", "--masses", "100,120,80,90,110,70", "--size", "1U"]) == 1
    out = capsys.readouterr().out
    assert "ajouter une attache intermédiaire" in out and "NON CONFORME" in out
    assert main(["check-stack", "--masses", "100,120,80,90,110,70", "--size", "1U", "--tie", "27.5", "--tie", "57.5"]) == 0


def test_check_stack_from_mission(capsys):
    code = main(["check-stack", str(REPO / "examples" / "mech" / "mission_1u_stack.yaml"), "--root", str(REPO)])
    out = capsys.readouterr().out
    assert code == 1 and "pack2: no mass in the part record" in out and "add a mid-stack tie" in out


def test_check_stack_from_mission_with_working_masses(capsys):
    """--masses beside a mission file is applied to the stations in position order and named in the output, never dropped."""
    mission = str(REPO / "examples" / "configurator" / "ref-3u-gc-a.yaml")
    assert main(["check-stack", mission, "--root", str(REPO)]) == 1
    plain = capsys.readouterr().out
    assert "station mass 600 g" in plain and "no mass in the part record" in plain and "Incomplete" in plain
    assert main(["check-stack", mission, "--root", str(REPO), "--masses", "184,80,200,90"]) == 1
    out = capsys.readouterr().out
    assert "station mass 554 g" in out and "eps 184 g, obc 80 g, mtq 200 g, radio 90 g" in out and "these masses only" in out
    assert "no mass in the part record" not in out and "Incomplete" not in out and "Stack length 86.8 mm" in out
    # ? keeps the part record, which holds no mass here: the run stays incomplete
    assert main(["check-stack", mission, "--root", str(REPO), "--masses", "184,?,200,90"]) == 1
    out = capsys.readouterr().out
    assert "obc: no mass in the part record" in out and "Incomplete" in out
    assert main(["--lang", "fr", "check-stack", mission, "--root", str(REPO), "--masses", "184,80"]) == 2
    assert "une valeur par station" in capsys.readouterr().err
    assert main(["check-stack", str(REPO / "examples" / "configurator" / "ref-6u-gc-b.yaml"), "--root", str(REPO), "--masses", "100,100"]) == 2
    assert "--stack" in capsys.readouterr().err


def test_missing_file_is_reported(capsys):
    assert main(["check-stack", "no-such-file.yaml", "--root", str(REPO)]) == 2


def test_build_into_another_folder(tmp_path, capsys, monkeypatch):
    import builtins

    real = builtins.__import__

    def no_cadquery(name, *args, **kwargs):
        if name == "cadquery":
            raise ImportError("cadquery switched off for this test")
        return real(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_cadquery)
    assert main(["build", "--out", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "CadQuery is not installed" in out
    assert len(list((tmp_path / "drawings").glob("*.svg"))) == 9 and len(list((tmp_path / "records").glob("*.yaml"))) == 9


def test_register_adds_the_mech_group():
    import argparse

    parser = argparse.ArgumentParser()
    register(parser.add_subparsers(dest="command"), "en")
    args = parser.parse_args(["mech", "pitch"])
    assert args.func(args) == 0
