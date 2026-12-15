"""Shared helpers of the gencube.hw tests (a plain module; each test file imports the ``boards`` fixture from it)."""

from __future__ import annotations

import copy
from pathlib import Path

import pytest

from gencube.hw.model import Board, board_ids, load_board, load_profile, read_board_file

REPO = Path(__file__).resolve().parents[2]
EXAMPLES = REPO / "examples" / "hw"
HW = REPO / "hardware" / "electrical"
BLANKS = ["gc-blank-load", "gc-blank-power", "gc-blank-computer"]
BENCH = "gc-bench-mb"
PROFILES = ["GC-A", "GC-B"]


@pytest.fixture(scope="session")
def boards() -> dict[tuple[str, str], Board]:
    return {(bid, profile): load_board(bid, profile=profile) for bid in board_ids() for profile in PROFILES}


def variant(board_id: str, edit, profile: str = "GC-A") -> Board:
    """A board built from the repository description after ``edit(raw)`` has changed it: for tests that break a rule."""
    raw = read_board_file(HW / "boards" / f"{board_id}.yaml")
    raw = copy.deepcopy(raw)
    edit(raw)
    return Board(raw, load_profile(profile))
