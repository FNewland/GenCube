"""`gencube <package> ...` reaches each sub-package's own command line."""

import pytest

from gencube.cli import PACKAGES, _package_call, main


def test_first_positional_decides():
    assert _package_call(["--lang", "fr", "mech", "pitch"]) == ("mech", ["--lang", "fr", "pitch"])
    assert _package_call(["validate", "mech"]) is None
    assert _package_call(["--public-only", "fsw", "list"]) == ("fsw", ["--public-only", "list"])
    assert _package_call([]) is None


@pytest.mark.parametrize("name", PACKAGES)
def test_every_package_answers_help(name, capsys):
    with pytest.raises(SystemExit) as exit_:
        main([name, "--help"])
    assert exit_.value.code == 0 and "usage" in capsys.readouterr().out.lower()
