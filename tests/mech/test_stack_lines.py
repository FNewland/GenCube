"""``stack_result_lines`` returns the lines that ``check-stack`` prints, for callers that show them elsewhere."""

from pathlib import Path

from gencube.mech import cli
from gencube.mech.mission import check_mission

MISSION = Path(__file__).resolve().parents[2] / "examples" / "worked" / "3u-teaching" / "mission.yaml"


def test_lines_are_what_the_command_prints(capsys):
    result, info = check_mission(MISSION)
    lines = cli.stack_result_lines(result, info, "en")
    cli.print_stack_result(result, info, "en")
    assert capsys.readouterr().out.splitlines() == lines
    assert lines and all(isinstance(line, str) for line in lines)


def test_lines_follow_the_language():
    result, info = check_mission(MISSION, masses_g=[184, 80, 200, 90])
    assert cli.stack_result_lines(result, info, "fr") != cli.stack_result_lines(result, info, "en")
