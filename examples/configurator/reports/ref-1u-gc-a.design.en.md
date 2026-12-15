# Design report: GenCube reference 1U

Mission `ref-1u-gc-a`, size 1U, profile GC-A, baseline 0.1 of 2026-12-15.

**Status.** The design is INCOMPLETE: 48 item(s) to define or upload across 6 part(s).

Findings: 0 error(s), 15 warning(s), 5 note(s).

This report uses public-tier data only.

## Parameters and assumptions

- Board pitch 15.00 mm (from the profile).
- Of the rail length, 20.0 mm in all is taken as not usable inside the structure (rail stand-offs, end frames and panels at both ends). Assumed until the structure is chosen.
- An in-stack adapter adds 13.6 mm under its board. The value is read from the height budget of the adapter blank design (gencube hw height), where two connector body heights are estimates.
- Each built adapter is counted at 25.0 g. Assumed until the adapter blanks are designed.
- Harness and fasteners are counted as 5.0 % of the listed mass. Assumed.
- Centre-of-gravity estimate: each stack board is a point mass at the middle of its slot, on the axis of its stack column; position 1 sits at the -Z end of the usable length; the payload sits at the +Z end; a unit outside the stacks with no known position is placed at the geometric centre. This is a first estimate to be replaced by the CAD mass properties.

## Parts

| Designator | Part | Category | Stack / position | Options | Data tier |
|---|---|---|---|---|---|
| eps | GomSpace NanoPower P31u | eps | main / 1 | - | public |
| obc | SpaceLab UFSC OBDH 2.0 | obc | main / 2 | - | public |
| radio | Libre Space Foundation SatNOGS COMMS | uhf_radio | main / 3 | - | public |
| antenna | ISISPACE AntS deployable antenna system | antenna | +Z end | - | public |
| end-adapter | GenCube End adapter plate | mechanical_adapter | stack end, nut side | - | public |
| end-adapter-fixed | GenCube End adapter plate | mechanical_adapter | stack end, fixed side | - | public |

## Stack order and slot plan

### Stack main

Order as the mission gives it: eps, obc, radio. Order by rule: eps, obc, radio.

| Position | Designator | Pitches | Height from | Adapter | Height (mm) | From reference end (mm) |
|---|---|---|---|---|---|---|
| 1 | eps | 1 | assumed one pitch | no adapter | 15.00 | 5.00 |
| 2 | obc | 1 | assumed one pitch | computer blank | 28.60 | 20.00 |
| 3 | radio | 1 | assumed one pitch | load-board blank | 28.60 | 48.60 |

Stack length 71.80 mm between the inner faces of the end adapters, in column 0. The mechanical check (gencube mech check-stack) states the same length.

Rail length 113.5 mm, usable inside 93.5 mm, payload length 15.0 mm.

| Column | Stacks (mm) | Payload (mm) | Margin (mm) | Fits |
|---|---|---|---|---|
| 0 | 71.80 | 15.0 | 6.70 | yes |

## Stack check of the bare boards

### Stack main

Pins in use: used by one board: 38, conflict: 7, agreement: 8.

- [error] H1-7: different signals. obc has GPIO (GPIO_0), radio has UART_RX (UART_C_FROM_BUS).
- [error] H1-8: different signals. obc has GPIO (GPIO_1), radio has UART_RX (UART_D_FROM_BUS).
- [error] H1-9: different signals. obc has GPIO (GPIO_2), radio has SPI_CS (SPI_A_CS).
- [error] H1-11: different signals. obc has GPIO (GPIO_3), radio has SPI_SCK (SPI_A_CLK).
- [error] H1-12: different signals. obc has GPIO (GPIO_7), radio has SPI_MISO (SPI_A_MISO).
- [error] H2-11: power against signal. obc has SPI_MOSI (SPI_0_MOSI), radio has VBAT (VBAT_2).
- [error] H2-12: power against signal. obc has SPI_SCK (SPI_0_CLK), radio has VBAT (VBAT_1).
- [warning] eps: no stack pin table is loaded, so its pins were not checked.
- [note] obc needs an adapter (computer blank): 30 pin(s) to leave open, 7 hazardous.
- [note] radio needs an adapter (load-board blank): 18 pin(s) to leave open, 7 hazardous.

The check above is of the boards as delivered, stacked without adapters. The adapter builds below leave every conflicting pin open.

## Adapter builds

| Designator | Blank | Status | Pins connected | Pins left open | Hazard pins | Links | To confirm |
|---|---|---|---|---|---|---|---|
| eps | no adapter | pin table needed | - | - | - | - | - |
| obc | computer blank | build proposed | 10 | 30 | H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12 | H1-45->H2-27 (L1), H1-46->H2-28 (L2) | - |
| radio | load-board blank | build proposed | 12 | 18 | H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12 | - | - |

### Adapter for obc (`spacelab.obdh2.gc-a`)

Connected (backbone function and pin, then the board pin where it differs): I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46, P3V3 H2-27->H1-45, P3V3 H2-28->H1-46
Left open: H1-7, H1-8, H1-9, H1-11, H1-12, H1-17, H1-18, H1-19, H1-20, H1-29, H1-30, H1-31, H1-32, H1-35, H1-37, H1-39, H1-40, H1-45, H1-46, H2-3, H2-4, H2-8, H2-11, H2-12, H2-13, H2-14, H2-35, H2-36, H2-49, H2-51
Harness breakout, port class P1, connector -: H2-49, H2-51
Open pins that could be brought out, by port class: P4: H1-17, H1-19; P8: H1-35, H1-37, H1-39, H1-40, H2-11, H2-12, H2-13, H2-14

Checks before first power-on:

1. Check the board's pin table against the vendor document before the adapter is built.
2. Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.
3. Before the catalogue board is fitted: power the stack with the adapter alone and measure 5 V, 3.3 V and the battery bus at the adapter's board-side pins. Every pin that is not mapped must read open.
4. Measure each hazard pin open between the board side and the backbone side: H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12.
5. Check each link for continuity and the unlinked side for isolation: H1-45->H2-27, H1-46->H2-28.
6. With power off, measure the resistance from SDA and from SCL to 3.3 V on the assembled stack; it must match one pull-up set.
7. Measure resistance and capacitance from the board's mounting holes to 0 V before it goes on conductive spacers.
8. Check each harness breakout pin against the port class definition before a unit is plugged in.

### Adapter for radio (`libre-space.satnogs-comms.v0-3.gc-a`)

Connected (backbone function and pin, then the board pin where it differs): CAN_A_L H1-1, CAN_A_H H1-3, I2C_B_SCL H1-21, I2C_B_SDA H1-23, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46
Left open: H1-2, H1-4, H1-5, H1-6, H1-7, H1-8, H1-9, H1-10, H1-11, H1-12, H1-13, H1-15, H1-22, H1-24, H1-33, H1-34, H2-11, H2-12
Open pins that could be brought out, by port class: P3: H1-2, H1-4; P4: H1-5, H1-6, H1-7, H1-8, H1-13, H1-15, H1-22, H1-24; P8: H1-9, H1-10, H1-11, H1-12

Checks before first power-on:

1. Check the board's pin table against the vendor document before the adapter is built.
2. Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.
3. Before the catalogue board is fitted: power the stack with the adapter alone and measure 5 V, 3.3 V and the battery bus at the adapter's board-side pins. Every pin that is not mapped must read open.
4. Measure each hazard pin open between the board side and the backbone side: H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12.
5. With power off, measure the resistance from SDA and from SCL to 3.3 V on the assembled stack; it must match one pull-up set.
6. With power off, measure about 60 ohm between CAN high and CAN low on the assembled stack (two 120 ohm terminators).
7. Measure resistance and capacitance from the board's mounting holes to 0 V before it goes on conductive spacers.

## Bus addresses, pull-ups and terminators

### I2C-A

| Designator | Joined by | Address | Proposed | Pull-ups |
|---|---|---|---|---|
| obc | stack | not known | - | not known |
| radio | stack | not known | - | not known |

Pull-up sets: 1 needed; fitted on -; not known or selectable on obc, radio; proposed place obc.
- obc: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.
- radio: set to not fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.

### I2C-B

| Designator | Joined by | Address | Proposed | Pull-ups |
|---|---|---|---|---|
| radio | stack | not known | - | not known |

Pull-up sets: 1 needed; fitted on -; not known or selectable on radio; proposed place radio.
- radio: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.

### CAN-A

| Designator | Joined by | Node id | Proposed | Terminator |
|---|---|---|---|---|
| radio | stack | not known | 1 | not known |

Terminators: 2 needed; fitted on -; not known or selectable on radio; proposed places radio.
- radio: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.

## Harness plan

| Harness | From | To | Class | Port | Class from | Pin data | Harness key (part, variant, revision, port) |
|---|---|---|---|---|---|---|---|
| W-antenna-rf | radio | antenna | - | coaxial cable | coaxial cable | define or upload | isispace.ants-deployable-antenna-system/-/-/rf |
| W1 | obc | payload | P1 | Small I2C sensor or actuator port | mission harness list | define or upload | mission/W1 |
| W-inhibits | switches | eps | - | Remove-before-flight, separation and kill switch lines go by harness to the power system. No adapter carries an inhibit function (owner ruling). | owner ruling | define or upload | gomspace.nanopower-p31u/-/-/inhibits |

## Mass

| Item | Quantity | Mass each (g) | Confidence |
|---|---|---|---|
| eps | 1 | 100.0 | second hand |
| obc | 1 | not known | unknown |
| radio | 1 | not known | unknown |
| antenna | 1 | 89.0 | extracted |
| end-adapter | 1 | 45.8 | derived |
| end-adapter-fixed | 1 | 45.9 | derived |
| Adapters (2) | 2 | 25.0 | assumed |
| Payload | 1 | 200.0 | - |
| Harness and fasteners allowance | - | 26.5 | assumed |
| **Total** | - | **557.2** | lower bound |

| Against | Limit (kg) | Margin (kg) | Fits | Confidence |
|---|---|---|---|---|
| CubeSat Design Specification Rev 14.1 | 2.00 | 1.443 | unknown (lower bound 0.557 kg) | confirmed |
| Exolaunch EXOpod Nova, 1U slot | 2.50 | 1.943 | unknown (lower bound 0.557 kg) | confirmed |
| Voyager (Nanoracks) NRCSD, 1U, ISS deployment | 2.40 | 1.843 | unknown (lower bound 0.557 kg) | confirmed |
| JAXA J-SSOD, 1U, ISS deployment | 1.33 | 0.773 | unknown (lower bound 0.557 kg) | confirmed |
| ISISPACE ISIPOD, 1U | 2.00 | 1.443 | unknown (lower bound 0.557 kg) | second hand |

### Centre of gravity

Estimate from the geometric centre, X, Y, Z in mm: 0.0, 0.0, 8.1.

Centre-of-gravity estimate: each stack board is a point mass at the middle of its slot, on the axis of its stack column; position 1 sits at the -Z end of the usable length; the payload sits at the +Z end; a unit outside the stacks with no known position is placed at the geometric centre. This is a first estimate to be replaced by the CAD mass properties.

| Against | Limit either way (mm) | Fits |
|---|---|---|
| cds | 20.0, 20.0, 20.0 | yes |
| exolaunch-nova | 20.0, 20.0, 20.0 | yes |
| nanoracks-nrcsd | 20.0, 20.0, 20.0 | yes |
| jssod | not known | not known |
| isispace | not known | not known |

## Power by mode

Power drawn by mode, from the mission's mode table and, where the table is silent, from the load each part record gives. Generation and battery sizing belong to the power analysis.

| Mode | Duty | eps | obc | radio | payload | Total (W) | Battery bus (A / limit) |
|---|---|---|---|---|---|---|---|
| Safe | 0.10 | 0.20 | 0.30 | 0.30 | ? | 0.80 + | 0.13 / 4.0 |
| Nominal | 0.80 | 0.20 | 0.40 | 0.30 | 0.40 | 1.30 | 0.22 / 4.0 |
| Downlink | 0.10 | 0.20 | 0.40 | 4.00 | ? | 4.60 + | 0.77 / 4.0 |

Orbit average: 1.58 W.

Battery bus current is checked against 2.0 A per stack pin (assumed).

## Payload against contract 1u-gc-a

| Item | Payload | Contract | Fits |
|---|---|---|---|
| payload mass | 200 | 300 | yes |
| payload envelope | [90, 96, 15] | [90, 96, 40] | yes |
| power on the 3.3 V rail | 0.4 | 0.5 | yes |
| data interfaces (port classes) | ['P1'] | ['P1', 'P3', 'P7'] | yes |
| thermal class | T0 | T0 | yes |
| largest payload power in a mode, against the contract's orbit-average total | 0.4 | 1.5 | not known |

## Thermal classes

The T0, T1 and T3 capacities are assumed values. They rest on a stack joint conductance that has not been measured for the product-line spacer; published values run from 0.05 to 1.04 W/K. Treat a pass as provisional until the joint is measured in vacuum.

Dissipation is the orbit average of each unit.

### Stack main

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| eps | not known | 0.20 | - | - |
| obc | not known | 0.39 | - | - |
| radio | not known | 0.67 | - | - |

### Units outside the stacks

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| antenna | not known | not known | - | - |

## Grounding classes

One ground reference point on the power system, strapped to the structure. Every other board or unit is isolated from the structure or tied to it through a resistor and capacitor.

| Class | Units |
|---|---|
| not known | eps, obc, radio, antenna |

## Export status

Reference designs avoid parts that need an export permit: propulsion, GNSS receivers that need a permit, and star trackers of 20 arcsec or better. Such parts may be in a mission; they are flagged here, and only vendor-published values are recorded for them.

No part is flagged.

> The regulatory, licensing and export information in this report is not guaranteed and must be checked with the authority concerned.

## Completeness

**The design is INCOMPLETE: 48 item(s) to define or upload across 6 part(s).**

- **gomspace.nanopower-p31u** (eps)
  - pin tables: define or upload: stack connector pin table; held in: NanoPower P31u Datasheet; ask the maker for it
  - electrical limits: define or upload: voltage ranges and current limits; held in: NanoPower P31u Datasheet; ask the maker for it
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: NanoPower P31u Datasheet; ask the maker for it
  - command set: define or upload: command and telemetry list; held in: NanoPower P31u Datasheet; ask the maker for it
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: NanoPower P31u Datasheet; ask the maker for it
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: NanoPower P31u Datasheet; ask the maker for it
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: NanoPower P31u Datasheet; ask the maker for it
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
  - define or upload: thermal interface class T0 to T4 (thermal.thermal_class)
  - define or upload: grounding class (grounding.grounding_class)
- **spacelab.obdh2** (obc)
  - electrical limits: define or upload: voltage ranges and current limits; held in: SpaceLab UFSC OBDH 2.0 repository; in the open design repository
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: SpaceLab UFSC OBDH 2.0 repository; in the open design repository
  - command set: define or upload: command and telemetry list; held in: SpaceLab UFSC OBDH 2.0 repository; in the open design repository
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: SpaceLab UFSC OBDH 2.0 repository; in the open design repository
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: SpaceLab UFSC OBDH 2.0 repository; in the open design repository
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: SpaceLab UFSC OBDH 2.0 repository; in the open design repository
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
  - define or upload: I2C address (buses[].address)
  - define or upload: mass (mechanical.mass)
  - define or upload: thermal interface class T0 to T4 (thermal.thermal_class)
  - define or upload: grounding class (grounding.grounding_class)
- **libre-space.satnogs-comms.v0-3** (radio)
  - electrical limits: define or upload: voltage ranges and current limits; held in: Libre Space Foundation SatNOGS COMMS repository; in the open design repository
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: Libre Space Foundation SatNOGS COMMS repository; in the open design repository
  - command set: define or upload: command and telemetry list; held in: Libre Space Foundation SatNOGS COMMS repository; in the open design repository
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: Libre Space Foundation SatNOGS COMMS repository; in the open design repository
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: Libre Space Foundation SatNOGS COMMS repository; in the open design repository
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: Libre Space Foundation SatNOGS COMMS repository; in the open design repository
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
  - define or upload: I2C address (buses[].address)
  - define or upload: mass (mechanical.mass)
  - define or upload: thermal interface class T0 to T4 (thermal.thermal_class)
  - define or upload: grounding class (grounding.grounding_class)
- **isispace.ants-deployable-antenna-system** (antenna)
  - pin tables: define or upload: pin tables of the other connectors; held in: Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001; published on the maker's site
  - electrical limits: define or upload: voltage ranges and current limits; held in: Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001; published on the maker's site
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001; published on the maker's site
  - command set: define or upload: command and telemetry list; held in: Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001; published on the maker's site
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001; published on the maker's site
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001; published on the maker's site
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001; published on the maker's site
  - define or upload: grounding class (grounding.grounding_class)
- **gencube.mech.end-adapter.generic-midside-4xm3** (end-adapter)
  - grounding: define or upload: bonding_resistance; held in: document not identified; not documented; measure on the unit (Bonding resistance from this part to the structure, four-wire, on first hardware (goal 2.5 mohm per joint, 20 mohm to the ground reference point).)
  - mechanical drawing: define or upload: stack_mount_holes; held in: Structure interface control document of the chosen vendor; ask the maker for it (Coordinates, size and thread of the holes that take the stack rods or standoffs in the end ribs or base plate)
  - mechanical drawing: define or upload: internal_envelope; held in: Structure interface control document of the chosen vendor; ask the maker for it (Inside envelope per module and the usable stack length between the end frames)
  - mechanical drawing: define or upload: rod_data; held in: Structure interface control document of the chosen vendor; ask the maker for it (Rod thread, length, material and the maker's torque and locking instructions)
- **gencube.mech.end-adapter.generic-midside-4xm3.tapped** (end-adapter-fixed)
  - grounding: define or upload: bonding_resistance; held in: document not identified; not documented; measure on the unit (Bonding resistance from this part to the structure, four-wire, on first hardware (goal 2.5 mohm per joint, 20 mohm to the ground reference point).)
  - mechanical drawing: define or upload: stack_mount_holes; held in: Structure interface control document of the chosen vendor; ask the maker for it (Coordinates, size and thread of the holes that take the stack rods or standoffs in the end ribs or base plate)
  - mechanical drawing: define or upload: internal_envelope; held in: Structure interface control document of the chosen vendor; ask the maker for it (Inside envelope per module and the usable stack length between the end frames)
  - mechanical drawing: define or upload: rod_data; held in: Structure interface control document of the chosen vendor; ask the maker for it (Rod thread, length, material and the maker's torque and locking instructions)

## All findings

- [warning] (adapters) eps: no stack pin table is loaded, so no adapter build can be proposed. Upload the pin table.
- [warning] (adapters) Stack main: the bare stack has 7 pin error(s). The proposed adapters leave those pins open; no bare board may be stacked before its adapter is fitted.
- [warning] (buses) I2C-A: the I2C address of obc is not recorded.
- [warning] (buses) I2C-A: the I2C address of radio is not recorded.
- [warning] (buses) I2C-A: 0 pull-up set(s) known fitted (-), 1 needed; not known or selectable on obc, radio. Proposed place: obc.
- [warning] (buses) I2C-B: the I2C address of radio is not recorded.
- [warning] (buses) I2C-B: 0 pull-up set(s) known fitted (-), 1 needed; not known or selectable on radio. Proposed place: radio.
- [warning] (buses) CAN-A: 0 terminator(s) known fitted (-), 2 needed; not known or selectable on radio. Proposed places: radio.
- [warning] (budgets) Mass total is a lower bound: 2 part(s) have no recorded mass (obc, radio).
- [warning] (budgets) Mass against the limit of 2.00 kg: unknown. 0.56 kg is a lower bound while masses are missing; define or upload them.
- [warning] (budgets) The mission states no payload power for mode(s) safe, downlink; it is counted as unknown there, and the totals are lower bounds. Define it in the mode table, 0 W included.
- [warning] (budgets) Power totals are lower bounds: no load is known for payload.
- [warning] (thermal) No thermal class is recorded for antenna, eps, obc, radio; they are left out of the thermal sums.
- [warning] (grounding) Grounding class not known for eps, obc, radio, antenna. Measure hole-to-0 V resistance and capacitance at incoming inspection, then record the class.
- [warning] (completeness) The design rests on missing data: 48 item(s) to define or upload across 6 part(s).
- [note] (stack) Height budget: 86.8 mm used of 93.5 mm usable.
- [note] (buses) CAN-A: radio has no recorded node id; proposed id 1.
- [note] (budgets) Placed at the geometric centre for the centre-of-gravity estimate, for lack of a position: antenna, end-adapter, end-adapter-fixed.
- [note] (payload) The values of contract 1u-gc-a are placeholders marked assumed; the analyses replace them.
- [note] (export) No part of the mission is in a category named by the export ruling or marked as controlled.

---

The regulatory, licensing and export information in this report is not guaranteed and must be checked with the authority concerned.
