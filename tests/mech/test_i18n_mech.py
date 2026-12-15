"""English and French catalogues of gencube.mech hold the same keys and the same parameters."""

import re

from gencube.mech.i18n import LANGS, catalogue, t


def test_same_keys():
    en, fr = catalogue("en"), catalogue("fr")
    assert set(en) == set(fr)
    assert len(en) > 80


def test_same_parameters():
    en, fr = catalogue("en"), catalogue("fr")
    for key in en:
        strip = lambda s: sorted(re.sub(r":[^}]*", "", p) for p in re.findall(r"\{([^}]*)\}", s))  # noqa: E731
        assert strip(en[key]) == strip(fr[key]), key


def test_status_notice_in_both_languages():
    assert "not for flight" in t("status.notice", "en")
    assert "pas pour le vol" in t("status.notice", "fr")
    assert LANGS == ("en", "fr")


def test_unknown_key_raises():
    import pytest

    with pytest.raises(KeyError):
        t("no.such.key", "en")
