# In-stack adapter blanks: requirements and design

Status: **unbuilt, unverified, not for flight**. Three designs on paper: `gc-blank-load`, `gc-blank-power`, `gc-blank-computer`. Source of truth: `hardware/electrical/boards/`. Licence: CERN-OHL-P-2.0.

## Purpose

A blank sits in the stack under one catalogue board. Its lower connector plugs into the backbone; the board plugs into its upper connector. The blank passes the GC-A core and leaves every other pin open. A build file (`gencube.adapter/1`) says which link positions to fit for one board; the checker verifies the file before anyone solders. One printed-circuit design per blank, one build file per board.

A board that is not at the top of the stack and passes its own pins upward needs a second blank above it. That is a stack-level matter for the configurator.

## Requirements common to the three blanks

| Id | Requirement | How the design answers | Check |
|---|---|---|---|
| A-01 | Outline 90.17 mm by 95.89 mm and four 3.2 mm holes from the profile; 6.4 mm keep-out at each hole | `mechanical: {outline: profile, holes: profile}`; holes are isolated, unplated | `mechanical` |
| A-02 | Socket above and pins below must not share holes | surface-mount socket on the top face, surface-mount terminal strip on the bottom face, same XY position; or a two-board sandwich (see Construction) | drawing, KiCad file |
| A-03 | Every core function is continuous from the lower to the upper connector | lower core pins sit on the function net; three ground pins are plain copper; every other core pin reaches the upper connector through links fitted as delivered | `core_continuity` |
| A-04 | Every non-core pin is open as delivered | lower non-core pins have a pad and nothing else; upper non-core pins reach only open link positions | `non_core_open` |
| A-05 | The stack pins carry the stated loads at the profile's 2.0 A per pin | rails on two pins (4.0 A), ground on four (8.0 A); stated loads 3.0 A battery, 2.0 A on 5 V, 2.0 A on 3.3 V, 7.0 A of return | `power_pin_current` |
| A-06 | A link field maps up to eight service lines | lines `S1` to `S8`; each can be joined to any upper pin (`SM`), to a core signal (`SS`) and to harness pins (`HL`) | `service_lines` |
| A-07 | A rail can be taken to any upper pin | power field `PM`: four rails by 104 pins, two positions in series for each pair | `two_link_rule` |
| A-08 | One link fitted, or left in place, by mistake never joins two supply nets | every path between a wirable pin and a rail crosses two positions that belong to that pair alone; rail and ground core links are doubled too | `single_link_power_short`, `two_link_rule`, and the same enumeration on every build |
| A-09 | No inhibit function; inhibit pins never pass | no inhibit net exists on a blank; the build check refuses a build that touches a pin the part record marks as a switch terminal | `no_inhibit_routing`, build finding `inhibit_routed` |
| A-10 | Harness connectors by port class | four latching connectors per blank; supply pins behind their own open link; signal pins selectable to service lines | netlist |
| A-11 | No terminator or pull-up as delivered | one split CAN terminator behind two open links; no pull-up on the blank | `bus_rules` |
| A-12 | The link positions fit the board | packed on a plain grid in the free area of the two faces | `link_area` (routing space not assessed) |

## Design description

**Core.** Sixteen pins, ten functions. H2-29, H2-30 and H2-32 are copper from face to face. The six signal pins each pass through one closed solder bridge that can be cut. The six rail pins and H2-31 each pass through two 0 ohm links in series, rated at 2 A or more. Two in series cost resistance in the rail; they buy this: a build that must keep a battery pin of another voltage class off the backbone stays safe when one of the two links is left in place by mistake.

**Power field `PM`.** For each of 3.3 V, 5 V, battery and 0 V, and each of the 104 upper pins, two open positions in series with a private node between them: 832 positions. Assumed 1 A per path; a board that needs more uses two pins.

**Service field `SM`, source field `SS`, harness field `HL`.** Eight lines. `SM` joins a line to any upper pin (832 positions). `SS` joins a line to one of the six core signals (48 positions). `HL` joins a line to a harness signal pin. A re-mapped bus (for instance a second I2C bus that a computer has on other pins) takes one line per signal. A UART pair to a harness takes two lines, and the crossing is a matter of which pin goes to which line.

**Harness supply pins.** Each supply pin of a harness connector has one open link to its own rail and to no other. The current core schema has no field to ask for these links in a build file; they are fitted by a note in the build until the schema gains one.

**Position count.** Load blank 1 855, computer blank 1 883, power blank 2 715. On a plain grid they fill about 40 % of each face of the load and computer blanks. On the power blank the bottom face is about 90 % full, which leaves no room for tracks: see Open questions.

## Construction

Two ways to keep socket and pins off the same holes. The netlist is the same for both.

1. **Surface-mount on both faces** (drawn in the generated files). Candidate parts: a 2 x 26 surface-mount socket strip on top and a 2 x 26 surface-mount terminal strip underneath, two of each. No through-hole anchorage, so the rods and spacers carry all the load and the spacer lengths are set from measured connector heights so that the connectors float.
2. **Two-board sandwich.** A thin upper board with through-hole sockets and the link fields, a thin lower board with through-hole pins, joined by a small mezzanine that carries only the ten core nets. Taller and heavier, twice the assembly, no doubt about the land pattern.

The pitch question decides between them. H1 and H2 are two double-row strips whose centres are 5.08 mm apart, so the inner solder tails of the two strips face each other across 2.54 mm. The tail span of the surface-mount style is not on the catalogue page. If the tails collide, construction 1 is not possible with standard parts.

## Height budget

Run `python -m gencube.hw height gc-blank-load`. Values in millimetres.

| Item | Value | Status |
|---|---|---|
| Socket body of the board below | 11.05 | catalogue |
| Terminal strip body under the blank | 2.5 | estimate; not on the page read |
| Blank | 1.6 | assumed |
| Socket body on the blank | 8.5 | estimate; not on the page read |
| Gap imposed by 10.59 mm tails of the board above (insertion at most 7.24 mm) | 3.35 | derived |
| Board above | 1.6 | assumed |
| Lower board top face to upper board top face | 28.6 | two estimates inside |

Against a pitch of 15 mm the blank costs 13.6 mm, close to one board slot. The 5.84 mm post of the terminal strip lies inside the 3.68 to 6.35 mm insertion range of the socket below.

## Load-board blank `gc-blank-load`

For a radio, an attitude unit or a payload interface board that takes its supply from the backbone.

| Connector | Port class | Pins |
|---|---|---|
| J10 | P1, small I2C port | 3.3 V, 5 V, 0 V, SDA, SCL, enable |
| J11 | P2, RS-485 or RS-422 | 5 V, 0 V, A, B, Y, Z, reset, shield |
| J12 | P3, CAN node | 3.3 V, 5 V, battery, 0 V, CAN low, CAN high |
| J13 | P4, UART with pulse per second | 3.3 V, 0 V, TX, RX, PPS, reset |

J12 has two extra open links that tap the backbone CAN for a harness-mounted node. Service lines carry signals only, 0.5 A assumed; the build check refuses a supply pin on a service line of this blank.

## Power-system blank `gc-blank-power`

For a power system or battery board, which feeds the rails.

- The battery pins pass by default and can be kept off the backbone (four links removed) when the board's bus is of another class. The build check compares the part's voltage range with the profile's.
- The eight service lines may carry switched supply outputs to the harness. Every position of the service and harness fields is doubled and sized for 2 A (assumed).
- No inhibit function. Switch terminals of the power system that sit on stack pins stay open on the blank; the switches are wired by the power system's own harness.

| Connector | Port class | Pins |
|---|---|---|
| J10, J11 | P9, switched supply outputs | two outputs, two returns each |
| J12 | P3, CAN node | 3.3 V, 5 V, battery, 0 V, CAN low, CAN high |
| J13 | P1, small I2C port | 3.3 V, 5 V, 0 V, SDA, SCL, enable |

## Computer blank `gc-blank-computer`

For an on-board computer.

| Connector | Port class | Pins |
|---|---|---|
| J10 | P4, UART with pulse per second | 3.3 V, 0 V, TX, RX, PPS, reset |
| J11 | P2, RS-485 or RS-422 | 5 V, 0 V, A, B, Y, Z, reset, shield |
| J12 | P1, small I2C port | 3.3 V, 5 V, 0 V, SDA, SCL, enable |
| J13 | P3, CAN node | 3.3 V, 5 V, battery, 0 V, CAN low, CAN high |
| J14 | none yet: debug port | reference voltage, 0 V, six lines assigned by the build |

J13 takes a CAN unit on a harness, such as a payload on CAN (owner ruling of 15 December 2026). As on the load-board blank, it has two extra open links that tap the backbone CAN.

J14 serves the external debug port that profile GC-B asks for. No port class covers it, so a build names the connector directly and the checker warns that the class differs.

## What the blanks do not do

- No level translation, no I2C buffer, no bus isolation. A board with other logic levels or a stuck bus needs an active adapter, which is a different design.
- No regulation. A board of another battery class is kept off the bus; it is not converted.
- A plain ground pin (H2-29, H2-30, H2-32) cannot be isolated. A board that uses one of these positions for anything else cannot use a blank.
- A rail on a signal line by one wrong link is possible on the load and computer blanks (the service field is single). The build check counts these cases; the continuity test before first power-on is the protection.

## Open questions

- Tail span and body heights of the two surface-mount connector families: ask the maker for the drawings, or measure samples. Decides the construction and the stack height.
- Solder-bridge geometry and track width for 0.5 A, 1 A and 2 A in vacuum; contact resistance of two extra links per rail pin.
- Whether about 1 900 positions can be routed on six layers, and about 2 700 on the power blank. A smaller power blank (fewer pins reachable by the doubled service field) is the fallback.
- How about 1 900 open positions are inspected after assembly.
- Outgassing data of the connector bodies and of the laminate.
- Vibration: a blank is a light board on the standard holes; the surface-mount joints must not carry load.
