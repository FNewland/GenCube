"""The "fewest interface boards" analysis."""

import pytest

from gencube.configurator import adapter_families
from gencube.configurator.families import families_text
from gencube.core import Catalogue

from cfg_helpers import board, box, CORE, PRIVATE, REPO  # noqa: F401 (box is a fixture)


def test_boards_with_identical_builds_share_one(box):
    extra = {"H1-10": {"function": "UART_TX"}, "H1-12": {"function": "UART_RX"}}
    box.public(board("t.a", "obc", pins={**CORE, **extra}))
    box.public(board("t.b", "obc", pins={**CORE, **extra}))                                # same pins as t.a
    box.public(board("t.c", "obc", pins={**CORE, "H1-14": {"function": "GPIO"}}))          # other blocked pin, same connections
    box.public(board("t.d", "uhf_radio", pins={**CORE, **extra}))                          # other blank
    box.public(board("t.e", "obc", pins={k: v for k, v in CORE.items() if k != "H1-41"} | {"H1-41": {"function": "GPIO"}}))  # uses a core pin otherwise
    box.public(board("t.f", "obc", pins={k: v for k, v in CORE.items() if not k.startswith("H1-4")} | {"H2-1": {"function": "GPIO"}}))  # leaves I2C out
    box.public(board("t.core", "eps"))                                                     # core only
    box.public(board("t.none", "sband_tx", pins={}))                                       # no pin table
    result = adapter_families(box.cat())
    assert result["boards_needing_adapter"] == 6 and result["boards_without_adapter"] == ["t.core"] and result["no_pin_table"] == ["t.none"]
    strict = {tuple(b["boards"]) for b in result["builds_strict"]}
    assert ("t.a", "t.b") in strict and len(result["builds_strict"]) == 5
    physical = {tuple(b["boards"]) for b in result["builds_physical"]}
    assert ("t.a", "t.b", "t.c") in physical and len(result["builds_physical"]) == 4
    merged = {tuple(b["boards"]) for b in result["builds_merged"]}
    # t.f does not use H1-41/43, so the build of t.a serves it; t.e uses H1-41 for something else and must stay apart
    assert ("t.a", "t.b", "t.c", "t.f") in merged and ("t.e",) in merged and len(result["builds_merged"]) == 3
    assert result["by_blank"]["computer"] == {"boards": 5, "builds_strict": 4, "builds_physical": 3, "builds_merged": 2}
    chosen = adapter_families(box.cat(), ["t.a", "t.d"])
    assert chosen["parts_considered"] == 2 and len(chosen["builds_strict"]) == 2


def test_counts_only_text_names_no_board(box):
    box.public(board("t.secretboard", "obc", pins={**CORE, "H1-10": {"function": "UART_TX"}}))
    result = adapter_families(box.cat())
    for lang in ("en", "fr"):
        assert "t.secretboard" in families_text(result, lang, names=True)
        text = families_text(result, lang, names=False)
        assert "t.secretboard" not in text and "H1-" not in text and "| 1 | 1 |" in text


@pytest.mark.skipif(not (PRIVATE / "parts").is_dir(), reason="private store not present")
def test_summary_document_matches_the_private_store():
    cat = Catalogue(root=REPO, private=PRIVATE)
    result = adapter_families(cat)
    assert len(result["builds_merged"]) <= len(result["builds_physical"]) <= len(result["builds_strict"]) <= result["boards_needing_adapter"]
    doc = (REPO / "docs" / "configurator" / "ADAPTER_FAMILIES.md").read_text(encoding="utf-8")
    assert families_text(result, "en", names=False).strip() in doc
    # the public summary carries counts only: no id of a commercial part, no pin name
    for part_id in cat.ids("part"):
        if not cat.part(part_id).open_hardware:
            assert part_id not in doc
    assert "H1-" not in doc and "H2-" not in doc
