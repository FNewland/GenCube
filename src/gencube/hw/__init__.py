"""GenCube electrical hardware: board descriptions, netlist checks, adapter build verification, generated files.

The boards described under ``hardware/electrical/`` are open-hardware designs (CERN-OHL-P-2.0) that have
not been built or measured. A passing check is a statement about a description.
"""

from .build import BuildResult, apply_build, board_for, load_build
from .check import CheckResult, all_passed, check_board
from .model import Board, BoardError, board_ids, load_board, load_profile

__all__ = [
    "Board", "BoardError", "BuildResult", "CheckResult", "all_passed", "apply_build", "board_for", "board_ids",
    "check_board", "load_board", "load_build", "load_profile",
]
