# GenCube electrical hardware: documents

Status of all four designs: **unbuilt, unverified, not for flight**. Each is a description that a program can check and a layout must reproduce. Nothing here has been built or measured. Licence of the hardware: CERN-OHL-P-2.0.

| Document | Content |
|---|---|
| `bench-motherboard.md` | Requirements and design of the test-bench motherboard `gc-bench-mb` |
| `adapter-blanks.md` | Requirements and design of the three in-stack blanks: common part, then `gc-blank-load`, `gc-blank-power`, `gc-blank-computer` |
| `board-format-and-checks.md` | The declarative board format, the checks, and how a build file is verified |
| `bill-of-materials.md` | Candidate parts per board, with status, current, mating-cycle and outgassing data |
| `bring-up-and-safe-to-mate.md` | Measurements before a bought board goes on the bench, and the first power-on sequence |
| `kicad-status.md` | What was generated for KiCad, what the tools reported, and what remains to be done |

## Commands

```
python -m gencube.hw check [BOARD] [--profile GC-A]
python -m gencube.hw build BUILD.yaml [--part PART.yaml | --private DIR | --public-only]
python -m gencube.hw generate [-o DIR]
python -m gencube.hw height BOARD
python -m gencube.hw kicad-check
```

Add `--lang fr` before the command for French output.

## Owner rulings these designs follow

- The bench motherboard and the blanks are designed in parallel.
- Three blanks: load board, power system, computer. A build file per catalogue board.
- Every non-core pin is open as delivered.
- No inhibit function on an adapter. Inhibit pins never pass through. Inhibit lines go by harness.
- Per-pin current 2.0 A (profile assumption) until a blank has been tested.
