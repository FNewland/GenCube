# Design report: GenCube reference 3U

Mission `ref-3u-gc-a`, size 3U, profile GC-A, baseline 0.1 of 2026-12-15.

**Status.** The design is INCOMPLETE: 78 item(s) to define or upload across 10 part(s).

Findings: 0 error(s), 17 warning(s), 6 note(s).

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
| eps | ISISPACE ICEPS2 / iEPS (compact EPS) | eps | main / 1 | - | public |
| obc | AcubeSAT (SpaceDot) OBC/ADCS board | obc | main / 2 | - | public |
| mtq | ISISPACE iMTQ v2 | magnetorquer | main / 3 | - | public |
| radio | Libre Space Foundation SatNOGS COMMS | uhf_radio | main / 4 | - | public |
| sun | SolarMEMS nanoSSOC-D60 | sun_sensor | side panels | - | public |
| antenna | ISISPACE AntS deployable antenna system | antenna | +Z end | - | public |
| tray | GenCube Unit tray | mechanical_adapter | payload bay | - | public |
| end-adapter | GenCube End adapter plate | mechanical_adapter | stack end, nut side | - | public |
| end-adapter-fixed | GenCube End adapter plate | mechanical_adapter | stack end, fixed side | - | public |
| mid-tie | GenCube Mid-stack tie frame | mechanical_adapter | mid stack | - | public |

## Stack order and slot plan

### Stack main

Order as the mission gives it: eps, obc, mtq, radio. Order by rule: eps, obc, mtq, radio.

| Position | Designator | Pitches | Height from | Adapter | Height (mm) | From reference end (mm) |
|---|---|---|---|---|---|---|
| 1 | eps | 1 | assumed one pitch | no adapter | 15.00 | 5.00 |
| 2 | obc | 1 | assumed one pitch | computer blank | 28.60 | 20.00 |
| 3 | mtq | 1 | assumed one pitch | no adapter | 15.00 | 48.60 |
| 4 | radio | 1 | assumed one pitch | load-board blank | 28.60 | 63.60 |

Stack length 86.80 mm between the inner faces of the end adapters, in column 0. The mechanical check (gencube mech check-stack) states the same length.

Rail length 340.5 mm, usable inside 320.5 mm, payload length 120.0 mm.

| Column | Stacks (mm) | Payload (mm) | Margin (mm) | Fits |
|---|---|---|---|---|
| 0 | 86.80 | 120.0 | 113.70 | yes |

## Stack check of the bare boards

### Stack main

Pins in use: agreement: 8, used by one board: 39.

- [warning] eps: no stack pin table is loaded, so its pins were not checked.
- [warning] mtq: no stack pin table is loaded, so its pins were not checked.
- [note] obc needs an adapter (computer blank): 17 pin(s) to leave open, 0 hazardous.
- [note] radio needs an adapter (load-board blank): 18 pin(s) to leave open, 0 hazardous.

The check above is of the boards as delivered, stacked without adapters. The adapter builds below leave every conflicting pin open.

## Adapter builds

| Designator | Blank | Status | Pins connected | Pins left open | Hazard pins | Links | To confirm |
|---|---|---|---|---|---|---|---|
| eps | no adapter | pin table needed | - | - | - | - | - |
| obc | computer blank | build proposed | 8 | 17 | - | - | - |
| mtq | no adapter | pin table needed | - | - | - | - | - |
| radio | load-board blank | build proposed | 12 | 18 | - | - | - |

### Adapter for obc (`acubesat.obc-adcs.v2-5.gc-a`)

Connected (backbone function and pin, then the board pin where it differs): CAN_A_L H1-1, CAN_A_H H1-3, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32
Left open: H1-45, H1-46, H1-47, H1-48, H1-49, H1-50, H1-52, H2-1, H2-3, H2-17, H2-18, H2-19, H2-20, H2-47, H2-48, H2-49, H2-51
Harness breakout, port class P3, connector -: H2-1, H2-3
Open pins that could be brought out, by port class: P4: H2-17, H2-18, H2-19, H2-20

Checks before first power-on:

1. Check the board's pin table against the vendor document before the adapter is built.
2. Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.
3. Before the catalogue board is fitted: power the stack with the adapter alone and measure 5 V, 3.3 V and the battery bus at the adapter's board-side pins. Every pin that is not mapped must read open.
4. With power off, measure the resistance from SDA and from SCL to 3.3 V on the assembled stack; it must match one pull-up set.
5. With power off, measure about 60 ohm between CAN high and CAN low on the assembled stack (two 120 ohm terminators).
6. Measure resistance and capacitance from the board's mounting holes to 0 V before it goes on conductive spacers.
7. Check each harness breakout pin against the port class definition before a unit is plugged in.

### Adapter for radio (`libre-space.satnogs-comms.v0-3.gc-a`)

Connected (backbone function and pin, then the board pin where it differs): CAN_A_L H1-1, CAN_A_H H1-3, I2C_B_SCL H1-21, I2C_B_SDA H1-23, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46
Left open: H1-2, H1-4, H1-5, H1-6, H1-7, H1-8, H1-9, H1-10, H1-11, H1-12, H1-13, H1-15, H1-22, H1-24, H1-33, H1-34, H2-11, H2-12
Open pins that could be brought out, by port class: P3: H1-2, H1-4; P4: H1-5, H1-6, H1-7, H1-8, H1-13, H1-15, H1-22, H1-24; P8: H1-9, H1-10, H1-11, H1-12

Checks before first power-on:

1. Check the board's pin table against the vendor document before the adapter is built.
2. Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.
3. Before the catalogue board is fitted: power the stack with the adapter alone and measure 5 V, 3.3 V and the battery bus at the adapter's board-side pins. Every pin that is not mapped must read open.
4. With power off, measure the resistance from SDA and from SCL to 3.3 V on the assembled stack; it must match one pull-up set.
5. With power off, measure about 60 ohm between CAN high and CAN low on the assembled stack (two 120 ohm terminators).
6. Measure resistance and capacitance from the board's mounting holes to 0 V before it goes on conductive spacers.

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
| obc | stack | not known | 1 | not known |
| radio | stack | not known | 2 | not known |

Terminators: 2 needed; fitted on -; not known or selectable on obc, radio; proposed places obc, radio.
- obc: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.
- radio: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.

## Harness plan

| Harness | From | To | Class | Port | Class from | Pin data | Harness key (part, variant, revision, port) |
|---|---|---|---|---|---|---|---|
| W-sun-port1 | obc | sun | P5 | Analogue sensor port | default of the category | define or upload | solarmems.nanossoc-d60/-/-/port1 |
| W-antenna-rf | obc | antenna | - | coaxial cable | coaxial cable | define or upload | isispace.ants-deployable-antenna-system/-/-/rf |
| W1 | obc | payload | P3 | CAN node port | mission harness list | define or upload | mission/W1 |
| W2 | obc | payload | P8 | High-speed payload data link | mission harness list | define or upload | mission/W2 |
| W-inhibits | switches | eps | - | Remove-before-flight, separation and kill switch lines go by harness to the power system. No adapter carries an inhibit function (owner ruling). | owner ruling | define or upload | isispace.iceps2-ieps-compact-eps/-/-/inhibits |

## Mass

| Item | Quantity | Mass each (g) | Confidence |
|---|---|---|---|
| eps | 1 | not known | unknown |
| obc | 1 | not known | unknown |
| mtq | 1 | not known | unknown |
| radio | 1 | not known | unknown |
| sun | 2 | 6.2 | extracted |
| antenna | 1 | 89.0 | extracted |
| tray | 1 | not known | unknown |
| end-adapter | 1 | 45.8 | derived |
| end-adapter-fixed | 1 | 45.9 | derived |
| mid-tie | 1 | 24.0 | derived |
| Adapters (2) | 2 | 25.0 | assumed |
| Payload | 1 | 900.0 | - |
| Harness and fasteners allowance | - | 58.4 | assumed |
| **Total** | - | **1225.5** | lower bound |

| Against | Limit (kg) | Margin (kg) | Fits | Confidence |
|---|---|---|---|---|
| CubeSat Design Specification Rev 14.1 | 6.00 | 4.775 | unknown (lower bound 1.225 kg) | confirmed |
| Exolaunch EXOpod Nova, 3U slot | 7.00 | 5.775 | unknown (lower bound 1.225 kg) | confirmed |
| Exolaunch EXOpod Nova, 3U XL slot | not known | - | not known | unknown |
| Voyager (Nanoracks) NRCSD, 3U, ISS deployment | 4.80 | 3.575 | unknown (lower bound 1.225 kg) | confirmed |
| JAXA J-SSOD, 3U, ISS deployment | 3.99 | 2.765 | unknown (lower bound 1.225 kg) | derived |
| Rocket Lab (Planetary Systems) Canisterized Satellite Dispenser, 3U | not known | - | not known | unknown |
| ISISPACE ISIPOD, 3U | 6.00 | 4.775 | unknown (lower bound 1.225 kg) | second hand |

### Centre of gravity

Estimate from the geometric centre, X, Y, Z in mm: 0.0, 0.0, 69.4.

Centre-of-gravity estimate: each stack board is a point mass at the middle of its slot, on the axis of its stack column; position 1 sits at the -Z end of the usable length; the payload sits at the +Z end; a unit outside the stacks with no known position is placed at the geometric centre. This is a first estimate to be replaced by the CAD mass properties.

| Against | Limit either way (mm) | Fits |
|---|---|---|
| cds | 20.0, 20.0, 70.0 | yes |
| exolaunch-nova | 20.0, 20.0, 70.0 | yes |
| exolaunch-nova-xl | not known | not known |
| nanoracks-nrcsd | 20.0, 20.0, 60.0 | NO |
| jssod | not known | not known |
| csd | not known | not known |
| isispace | not known | not known |

## Power by mode

Power drawn by mode, from the mission's mode table and, where the table is silent, from the load each part record gives. Generation and battery sizing belong to the power analysis.

| Mode | Duty | eps | obc | mtq | radio | sun | payload | Total (W) | Battery bus (A / limit) |
|---|---|---|---|---|---|---|---|---|---|
| Safe | 0.05 | 0.30 | 0.50 | 0.20 | 0.30 | 0.20 | ? | 1.50 + | 0.25 / 4.0 |
| Nominal | 0.75 | 0.30 | 0.80 | 0.60 | 0.30 | 0.20 | ? | 2.20 + | 0.37 / 4.0 |
| Imaging | 0.10 | 0.30 | 0.90 | 0.60 | 0.30 | 0.20 | 2.50 | 4.80 | 0.80 / 4.0 |
| Downlink | 0.10 | 0.30 | 0.80 | 0.60 | 5.00 | 0.20 | ? | 6.90 + | 1.15 / 4.0 |

Orbit average: 2.90 W.

Battery bus current is checked against 2.0 A per stack pin (assumed).

## Payload against contract 3u-gc-a

| Item | Payload | Contract | Fits |
|---|---|---|---|
| payload mass | 900 | 1500 | yes |
| payload envelope | [90, 96, 120] | [90, 96, 150] | yes |
| power on the 5 V rail | 2.5 | 3.0 | yes |
| data interfaces (port classes) | ['P3', 'P8'] | ['P1', 'P2', 'P3', 'P7', 'P8'] | yes |
| thermal class | T1 | T1 | yes |
| largest payload power in a mode, against the contract's orbit-average total | 2.5 | 6.0 | not known |

## Thermal classes

The T0, T1 and T3 capacities are assumed values. They rest on a stack joint conductance that has not been measured for the product-line spacer; published values run from 0.05 to 1.04 W/K. Treat a pass as provisional until the joint is measured in vacuum.

Dissipation is the orbit average of each unit.

### Stack main

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| eps | not known | 0.30 | - | - |
| obc | not known | 0.80 | - | - |
| mtq | not known | 0.58 | - | - |
| radio | not known | 0.77 | - | - |

### Units outside the stacks

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| sun | not known | 0.20 | - | - |
| antenna | not known | not known | - | - |

## Grounding classes

One ground reference point on the power system, strapped to the structure. Every other board or unit is isolated from the structure or tied to it through a resistor and capacitor.

| Class | Units |
|---|---|
| not known | eps, obc, mtq, radio, sun, antenna |

## Export status

Reference designs avoid parts that need an export permit: propulsion, GNSS receivers that need a permit, and star trackers of 20 arcsec or better. Such parts may be in a mission; they are flagged here, and only vendor-published values are recorded for them.

No part is flagged.

> The regulatory, licensing and export information in this report is not guaranteed and must be checked with the authority concerned.

## Completeness

**The design is INCOMPLETE: 78 item(s) to define or upload across 10 part(s).**

- **isispace.iceps2-ieps-compact-eps** (eps)
  - pin tables: define or upload: stack connector pin table; held in: ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001; published on the maker's site
  - electrical limits: define or upload: voltage ranges and current limits; held in: ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001; published on the maker's site
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001; published on the maker's site
  - command set: define or upload: command and telemetry list; held in: ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001; published on the maker's site
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001; published on the maker's site
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001; published on the maker's site
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001; published on the maker's site
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
  - define or upload: mass (mechanical.mass)
  - define or upload: thermal interface class T0 to T4 (thermal.thermal_class)
  - define or upload: grounding class (grounding.grounding_class)
- **acubesat.obc-adcs.v2-5** (obc)
  - electrical limits: define or upload: voltage ranges and current limits; held in: AcubeSAT (SpaceDot) OBC/ADCS board repository; in the open design repository
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: AcubeSAT (SpaceDot) OBC/ADCS board repository; in the open design repository
  - command set: define or upload: command and telemetry list; held in: AcubeSAT (SpaceDot) OBC/ADCS board repository; in the open design repository
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: AcubeSAT (SpaceDot) OBC/ADCS board repository; in the open design repository
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: AcubeSAT (SpaceDot) OBC/ADCS board repository; in the open design repository
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: AcubeSAT (SpaceDot) OBC/ADCS board repository; in the open design repository
  - define or upload: which backbone rail (5 V, 3.3 V or battery bus) feeds each supply pin of the board (stack pin functions P5V, P3V3 or VBAT in place of P_OTHER)
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
  - define or upload: I2C address (buses[].address)
  - define or upload: mass (mechanical.mass)
  - define or upload: thermal interface class T0 to T4 (thermal.thermal_class)
  - define or upload: grounding class (grounding.grounding_class)
- **isispace.imtq-v2** (mtq)
  - pin tables: define or upload: stack connector pin table; held in: iMTQv2 Option Sheet ISIS.iMTQv2.OS.001; published on the maker's site
  - electrical limits: define or upload: voltage ranges and current limits; held in: iMTQv2 Option Sheet ISIS.iMTQv2.OS.001; published on the maker's site
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: iMTQv2 Option Sheet ISIS.iMTQv2.OS.001; published on the maker's site
  - command set: define or upload: command and telemetry list; held in: iMTQv2 Option Sheet ISIS.iMTQv2.OS.001; published on the maker's site
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: iMTQv2 Option Sheet ISIS.iMTQv2.OS.001; published on the maker's site
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: iMTQv2 Option Sheet ISIS.iMTQv2.OS.001; published on the maker's site
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: iMTQv2 Option Sheet ISIS.iMTQv2.OS.001; published on the maker's site
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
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
- **solarmems.nanossoc-d60** (sun)
  - pin tables: define or upload: pin tables of the other connectors; held in: nanoSSOC-D60 Technical Specification, Interfaces & Operation; published on the maker's site
  - electrical limits: define or upload: voltage ranges and current limits; held in: nanoSSOC-D60 Technical Specification, Interfaces & Operation; published on the maker's site
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: nanoSSOC-D60 Technical Specification, Interfaces & Operation; published on the maker's site
  - command set: define or upload: command and telemetry list; held in: nanoSSOC-D60 Technical Specification, Interfaces & Operation; published on the maker's site
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: nanoSSOC-D60 Technical Specification, Interfaces & Operation; published on the maker's site
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: nanoSSOC-D60 Technical Specification, Interfaces & Operation; published on the maker's site
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: nanoSSOC-D60 Technical Specification, Interfaces & Operation; published on the maker's site
  - define or upload: ports of the unit with their port class and connector (ports)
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
- **gencube.mech.unit-tray** (tray)
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: document not identified; how to obtain it is not known (Bonding of the adapter to the structure is to be defined with the design.)
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: document not identified; how to obtain it is not known (Not designed yet.)
  - define or upload: mass (mechanical.mass)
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
- **gencube.mech.mid-stack-tie.gc-a** (mid-tie)
  - grounding: define or upload: bonding_resistance; held in: document not identified; not documented; measure on the unit (Bonding resistance from this part to the structure, four-wire, on first hardware (goal 2.5 mohm per joint, 20 mohm to the ground reference point).)
  - mechanical drawing: define or upload: internal_envelope; held in: Structure interface control document of the chosen vendor; ask the maker for it (Inside envelope per module and the usable stack length between the end frames)
  - mechanical drawing: define or upload: mid_height_features; held in: Structure interface control document of the chosen vendor; ask the maker for it (Holes or ledges on the side frames, ribs or rails at mid height that can take a mid-stack tie, with their heights)
  - thermal limits: define or upload: stack_joint_conductance; held in: document not identified; not documented; measure on the unit (Joint conductance of the stack path in vacuum for the chosen spacer, plating and torque (published range 0.05 to 1.04 W/K per board).)

## All findings

- [warning] (adapters) eps: no stack pin table is loaded, so no adapter build can be proposed. Upload the pin table.
- [warning] (adapters) obc: no supply input reaches a backbone rail with this adapter build. Its supply pins stay open and the part record does not say which rail feeds them: H1-47 (EPS_3V3_ADCS), H1-48 (EPS_3V3_SU), H1-49 (EPS_3V3_OBC), H1-50 (EPS_3V3_RW), H1-52 (EPS_5V_SU), H2-47 (EPS_5V_PANELS), H2-48 (EPS_5V_ADM), H2-49 (EPS_12V_SU), H2-51 (EPS_5V_ADM). The design is incomplete until that is defined.
- [warning] (adapters) mtq: no stack pin table is loaded, so no adapter build can be proposed. Upload the pin table.
- [warning] (buses) I2C-A: the I2C address of obc is not recorded.
- [warning] (buses) I2C-A: the I2C address of radio is not recorded.
- [warning] (buses) I2C-A: 0 pull-up set(s) known fitted (-), 1 needed; not known or selectable on obc, radio. Proposed place: obc.
- [warning] (buses) I2C-B: the I2C address of radio is not recorded.
- [warning] (buses) I2C-B: 0 pull-up set(s) known fitted (-), 1 needed; not known or selectable on radio. Proposed place: radio.
- [warning] (buses) CAN-A: 0 terminator(s) known fitted (-), 2 needed; not known or selectable on obc, radio. Proposed places: obc, radio.
- [warning] (budgets) Mass total is a lower bound: 5 part(s) have no recorded mass (eps, obc, mtq, radio, tray).
- [warning] (budgets) Centre-of-gravity estimate (0.0, 0.0, 69.4 mm) is outside the limit of 20, 20, 60 mm either way (nanoracks-nrcsd).
- [warning] (budgets) Mass against the limit of 6.00 kg: unknown. 1.23 kg is a lower bound while masses are missing; define or upload them.
- [warning] (budgets) The mission states no payload power for mode(s) safe, nominal, downlink; it is counted as unknown there, and the totals are lower bounds. Define it in the mode table, 0 W included.
- [warning] (budgets) Power totals are lower bounds: no load is known for payload.
- [warning] (thermal) No thermal class is recorded for antenna, eps, mtq, obc, radio, sun; they are left out of the thermal sums.
- [warning] (grounding) Grounding class not known for eps, obc, mtq, radio, sun, antenna. Measure hole-to-0 V resistance and capacitance at incoming inspection, then record the class.
- [warning] (completeness) The design rests on missing data: 78 item(s) to define or upload across 10 part(s).
- [note] (stack) Height budget: 206.8 mm used of 320.5 mm usable.
- [note] (buses) CAN-A: obc has no recorded node id; proposed id 1.
- [note] (buses) CAN-A: radio has no recorded node id; proposed id 2.
- [note] (budgets) Placed at the geometric centre for the centre-of-gravity estimate, for lack of a position: sun, antenna, end-adapter, end-adapter-fixed, mid-tie.
- [note] (payload) The values of contract 3u-gc-a are placeholders marked assumed; the analyses replace them.
- [note] (export) No part of the mission is in a category named by the export ruling or marked as controlled.

---

The regulatory, licensing and export information in this report is not guaranteed and must be checked with the authority concerned.
