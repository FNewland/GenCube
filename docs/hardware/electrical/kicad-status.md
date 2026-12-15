# KiCad output: what exists and what remains

Status: **unbuilt, unverified, not for flight**. The KiCad files are a placement on the correct outline with nets assigned. They are not a finished layout. No design-rule pass and no electrical-rule check is claimed.

## What was generated

`python -m gencube.hw generate` writes, per board, under `hardware/electrical/generated/<board>/`:

| File | Content |
|---|---|
| `<board>.net` | netlist in KiCad's s-expression form, one component per connector, link position and part |
| `<board>.nets.csv`, `<board>.links.csv` | every net with its pads; every link position with its reference, ends, delivered state and rating |
| `<board>.bom.csv` | bill of materials with candidate numbers and status |
| `<board>.drawing.en.svg`, `.fr.svg` | dimensioned drawing: outline, holes with coordinates, stack connector position, harness connectors, link fields per face |
| `kicad/<board>.kicad_pcb`, `.kicad_pro` | board file in the KiCad 7 format (version 20221018): outline on Edge.Cuts, holes, every footprint placed, every pad on its net, no tracks, no zones |

On a blank the outline is 90.17 mm by 95.89 mm, the holes are at (5.08, 5.08), (85.09, 5.08), (8.89, 90.805) and (82.55, 90.805), 3.2 mm, and pad H1-1 is at (13.97, 83.185) with H2 nearest the edge. A test reads these back from the generated file. The pin-to-pad order was read from the open PCB template that the profile cites and is to be confirmed on a bought board.

## What was run

KiCad 7.0.11 was installed on the build machine from the distribution packages. KiCad 8 and 9 were not available there; they open version 7 files, which has not been tried here. `python -m gencube.hw kicad-check` loads each board in KiCad's `pcbnew` module, runs its design-rule report and exports a layer picture with `kicad-cli`. The record is `hardware/electrical/generated/KICAD_TOOL_RUN.md`.

| Board | Loads in KiCad 7.0.11 | Footprints | Pads | Nets |
|---|---|---|---|---|
| `gc-bench-mb` | yes | 247 | 1 866 | 730 |
| `gc-blank-load` | yes | 1 866 | 3 951 | 565 |
| `gc-blank-computer` | yes | 1 894 | 4 009 | 567 |
| `gc-blank-power` | yes | 2 726 | 5 665 | 1 462 |

The design-rule report was run to see that the files are well-formed. It lists several hundred items on every board: unconnected pads (nothing is routed; the report stops counting at 499), footprints without a library, text sizes and silkscreen over copper. That is the expected state of a placement, and it is not a pass. The clearance and hole-spacing errors that the first run showed on the bench (two connectors placed on top of each other) were corrected in the description. No schematic file exists, so no electrical-rule check could be run.

## What remains to be done in KiCad

1. **Schematics.** Draw one per board from `<board>.net`, or import the netlist into the board and back-annotate. The link matrices are best drawn as hierarchical sheets. Then run the electrical-rule check.
2. **Real footprints.** Every footprint is a placeholder with one pad at each contact centre. Replace them with the makers' land patterns: the two surface-mount stack connectors first, since their tail span decides whether the surface-mount construction is possible.
3. **Bench support parts.** Add what the description leaves out: limit and lockout resistors, bypass capacitors and enable switches of the supply switches; monitor address straps; decoupling.
4. **Stack-up and rules.** Six layers on the blanks (planes for 0 V and the three rails), four on the bench; net classes for 0.5 A, 1 A, 2 A and 4 A paths; the 6.4 mm hole keep-out and 1.27 mm edge setback as rule areas.
5. **Placement of the link fields.** The generated grid shows that the positions fit. A real placement groups each pin's positions near the pin and leaves routing channels. On the power blank the bottom face is 90 % full on the plain grid, so the field must shrink or move to a sandwich board.
6. **Routing, zones, silkscreen.** Label every link position with its reference; the build report names positions by their id, and `<board>.links.csv` gives the reference for each id.
7. **Design-rule check with the fabricator's rules**, then compare the layout netlist with `<board>.net`.
8. **Fabrication outputs** and a first-article continuity test against `<board>.nets.csv`.
