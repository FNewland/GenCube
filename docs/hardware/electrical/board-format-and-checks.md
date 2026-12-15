# Board description format, checks and build verification

Status of the boards described in this format: **unbuilt, unverified, not for flight**. The checks prove properties of a description. They say nothing about a manufactured board until that board has been built to the description and tested.

## The format `gencube.hw.board/1`

One YAML file per board in `hardware/electrical/boards/`. A file may extend a base file (`extends:`); mappings merge, so a board overrides one entry of the base.

| Key | Meaning |
|---|---|
| `id`, `kind`, `blank`, `title` | identity; `kind` is `adapter_blank` or `bench_motherboard` |
| `status`, `licence` | must state `built: false`, `verified: false`, `flight: false` and `CERN-OHL-P-2.0` |
| `profiles`, `provenance` | backbone profiles the board serves; source and confidence, as in core files |
| `design_loads` | current each rail is sized for, in amperes; ground carries the sum |
| `mechanical` | outline and holes (`profile` on a blank), layers, link area, height items with their confidence |
| `connectors` | id, `kind` (`stack`, `patch`, `test`, `harness`, `power_in`, `switch`, `bond`), pins, and for a pin the net it is hard-wired to |
| `nets` | named copper: `function` (a core signal function), `inhibit: true` for a switch circuit, nodes |
| `links` | positions with two ends, `default` (`open` or `closed`), part, `rating_a`, group |
| `parts` | `series` parts conduct between their pins (switch, sense resistor, fuse); `load` parts do not join nets (resistor, clamp, monitor) |
| `generate` | repeated structures: `core` (pass-through of a blank), `matrix` (link field, `series: 2` doubles every position), `slot_core`, `mirror`, `repeat` |
| `states` | named sets of closed links used by the checks, for instance `bussed` on the bench |
| `hazards` | for each hazard of the list, how it is answered (`design`, `build_file`, `procedure`, `not_addressed`) and by which parts or link groups |

A node is `CONNECTOR.pin`, `PART.pin` or a net name. Connectivity is computed for any set of closed links; series parts are always taken as conducting, which is the worst case for isolation.

## Checks on a board

`python -m gencube.hw check` runs them against each profile the board names.

| Check | What it proves about the description |
|---|---|
| `status` | the status and licence are stated |
| `core_continuity` | blank: each core pin of the lower connector is joined to the same pin of the upper connector and to its function net; no two functions share a net |
| `non_core_open` | each non-core stack pin reaches no other pin and no part as delivered (its own patch post excepted on the bench) |
| `bench_default_isolated` | bench: the same for the core pins, as delivered |
| `slot_isolation` | bench: with every link open, no slot pin shares a net with another slot or with a backbone net |
| `bench_core_bus` | bench: with the slot links closed, each core pin is on its backbone net and no two functions are joined |
| `no_inhibit_routing` | blank: no inhibit net, connector or part exists. Bench: with every link closed, an inhibit circuit reaches only its own connector and switches, and touches no link |
| `power_pin_current` | pins per rail times the profile's per-pin current, limited by any link in series, cover the stated load; ground covers the sum |
| `single_link_power_short` | every single open link is closed in turn, from the delivered state and from each declared state; none joins two different supply nets |
| `two_link_rule` | with every link open, no wirable pin is one link away from a supply net: it is hard-wired or at least two positions away. This is why one mistake cannot short two rails after a build has wired a pin |
| `service_lines` | blank: at most eight lines, none with a fixed function, all floating as delivered |
| `bus_rules` | terminators and pull-ups are off as delivered and selectable; the bench offers the profile's count per bus |
| `ground_reference` | bench: one link joins 0 V and chassis; no other single link does; slot hole nets float as delivered |
| `mechanical` | outline, holes and stack pad positions follow the profile; bench slots lie inside the outline and do not overlap |
| `link_area` | blank: the positions fit the free area on a plain grid. Routing space is not assessed |
| `hazard_coverage` | every hazard has an answer and every part or group the answer names exists. A hazard answered `not_addressed` leaves the check open: it is listed, it is not a pass, and `hw check` ends with code 2 |

The tests in `tests/hw/test_boards.py` break a description on purpose (a non-core pin wired, a core link open, an inhibit net on a blank, a rail selector, a power field that is not doubled, two slots joined, a second ground reference, a terminator fitted) and require the matching check to fail.

## Verifying an adapter build file

`python -m gencube.hw build BUILD.yaml [--part PART.yaml]`

1. The build's `blank` selects the board. Each `mapping` entry becomes link positions: nothing for a pin on its own core position; the two `PM` positions for a rail taken to another pin; a service line with one `SS` and one `SM` position for a signal. A `blocked_pins` entry on a core position removes that pin's core links. A `harness_breakouts` entry takes one service line per pin.
2. The built netlist is compared with the request, pin by pin: each upper pin is on the asked function, on the asked harness pin, or open; the backbone side is untouched.
3. With the part record of the target board (public catalogue, private store, or `--part`), each connection is compared with the part's pin table: a rail on a signal pin, a signal on a supply pin, two different rails, a voltage range outside the profile's rail, a current above the path rating, and any connection to a pin the record marks as an inhibit terminal are errors. The board must also get a supply: a build that leaves every 5 V, 3.3 V or battery input of the board open is an error, and a build that leaves open supply pins whose rail the record does not identify (function `P_OTHER`) is incomplete, with what to define.
4. Every single open link is closed in turn in the built state, with the part's supply pins counted as supply nets. A case that joins two supply nets is an error. Cases that put a supply on a signal line are counted and reported.

Exit code 0: no error and the pin table was complete. 2: no error found, but the pin table is missing or partial, or the supply of the board cannot be shown, so the result is incomplete. 1: errors; the file must not be built. 3: the build file or the part file cannot be read or does not follow its schema; the message names the fields.

Examples in `examples/hw/`: three correct builds and one unsafe on purpose.

## Limits

- The checker reads a description, not copper. A layout must be compared with the generated netlist, and a built adapter gets the continuity test of the bring-up procedure.
- Patch leads on the bench are outside the netlist. The slot current limits are the protection there.
- A part record read by text extraction can be wrong. The build check is as good as the pin table it is given.
