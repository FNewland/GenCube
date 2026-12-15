"""The closed lists, the class interfaces, the message catalogue and the tier rule for public unit records."""

from pathlib import Path

import pytest

from gencube.core import vocab
from gencube.fsw import ProtocolStore, checksums, load_spec
from gencube.fsw.i18n import catalogue, t

REPO = Path(__file__).resolve().parents[2]
SPEC = load_spec(REPO)
STORE = ProtocolStore(REPO, use_private=False)
OPEN_LICENCES = {"Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause"}


def test_closed_lists_match_core_vocabulary():
    assert set(SPEC.framings) == {f.value for f in vocab.Framing}
    assert set(SPEC.patterns) == {p.value for p in vocab.TransactionPattern}
    assert set(SPEC.families) == {f.value for f in vocab.ProtocolFamily}


def test_checksum_rules_have_code_and_standard_check_values():
    assert set(SPEC.checksums) == set(checksums.RULES)
    for name, rule in SPEC.checksums.items():
        assert checksums.size(name) == rule["bytes"]
        if "check" in rule:
            assert checksums.compute(name, b"123456789") == rule["check"], name
    assert checksums.to_bytes("fletcher8", bytes([0x01, 0x07, 0x00, 0x00])) == bytes([0x08, 0x19])
    assert checksums.compute("nmea_xor", b"GPGGA") == 0x56 ^ 0x00 ^ (ord("G") ^ ord("P") ^ ord("G") ^ ord("G") ^ ord("A") ^ 0x56)


def test_every_class_of_the_brief_exists_with_both_languages():
    wanted = {"base", "eps", "battery", "uhf_radio", "sband_tx", "antenna_release", "magnetorquer", "reaction_wheel", "sun_sensor",
              "star_tracker", "magnetometer", "gnss", "adcs_integrated", "camera", "propulsion"}
    assert wanted <= set(SPEC.classes)
    assert SPEC.classes["propulsion"].status == "proposal"
    assert set(SPEC.classes["uhf_radio"].shapes) == {"frame_modem", "network_node"}
    for cls in SPEC.classes.values():
        groups = [(cls.operations, cls.telemetry)] + [(s.operations, s.telemetry) for s in cls.shapes.values()]
        assert set(cls.name) == {"en", "fr"}
        for ops, tms in groups:
            for name, op in ops.items():
                assert set(op.description) == {"en", "fr"}, (cls.id, name)
                for a in op.args:
                    assert a.type and set(a.description) == {"en", "fr"}, (cls.id, name, a.name)
            for name, tm in tms.items():
                assert tm.type and set(tm.description) == {"en", "fr"}, (cls.id, name)


def test_lists_have_both_languages():
    for group in (SPEC.framings, SPEC.patterns, SPEC.checksums, SPEC.builtin_hooks):
        for name, entry in group.items():
            assert set(entry["description"]) == {"en", "fr"}, name
    for name, pat in SPEC.patterns.items():
        for rname, role in {**pat["roles"], **pat["params"]}.items():
            assert set(role["description"]) == {"en", "fr"}, (name, rname)


def test_message_catalogue_parity():
    en, fr = catalogue("en"), catalogue("fr")
    assert set(en) == set(fr)
    import re
    for key in en:
        assert set(re.findall(r"\{(\w+)\}", en[key])) == set(re.findall(r"\{(\w+)\}", fr[key])), key
    assert t("validate.result_ok", "fr") != t("validate.result_ok", "en")
    assert "{" not in t("error.no_root", "fr")  # core keys are reached through the same function


def test_public_unit_records_are_synthetic_or_openly_sourced():
    ids = STORE.public_ids()
    families = set()
    for rid in ids:
        p = STORE.load(rid)
        text = STORE.path(rid).read_text(encoding="utf-8")
        if rid.startswith("synthetic."):
            assert "SYNTHETIC UNIT" in text.splitlines()[0]
            assert "no real product" in p.summary["en"]
            assert str(p.provenance.confidence) == "assumed"
            families.add(str(p.family))
        else:
            assert "OPEN RECORD" in text.splitlines()[0]
            assert p.provenance.source.licence in OPEN_LICENCES, rid
            assert p.provenance.source.url
            assert str(p.provenance.confidence) == "second_hand"
    assert families == {"register_map", "command_response", "ascii", "csp", "binary_framed", "canopen", "analogue_discrete"}


def test_no_vendor_command_set_in_the_repository():
    """Vendor names of units whose command sets are private must not appear among the public unit records."""
    vendors = ("isis", "gomspace", "endurosat", "clyde", "cubespace", "rocket", "sinclair", "nanoavionics", "syrlinks", "pumpkin", "arcsec", "novatel", "solarmems")
    for rid in STORE.public_ids():
        assert not any(v in rid for v in vendors), rid
    importer = (REPO / "src/gencube/fsw/importer.py").read_text(encoding="utf-8")
    assert "0xAD" not in importer and "0xCC" not in importer  # the extraction plan holds no command code
