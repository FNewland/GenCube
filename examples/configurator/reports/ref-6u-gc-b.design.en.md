# Design report: GenCube reference 6U

Mission `ref-6u-gc-b`, size 6U, profile GC-B, baseline 0.1 of 2026-12-15.

**Status.** The design is INCOMPLETE: 107 item(s) to define or upload across 11 part(s).

Findings: 0 error(s), 21 warning(s), 7 note(s).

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
| battery | GomSpace NanoPower BPX | battery | power / 1 | - | public |
| eps | GomSpace NanoPower P60 Dock | eps | power / 2 | - | public |
| obc | SpaceLab UFSC OBDH 2.0 | obc | avionics / 1 | - | public |
| adcs | AcubeSAT (SpaceDot) OBC/ADCS board | obc | avionics / 2 | - | public |
| mtq | ISISPACE iMTQ v2 | magnetorquer | avionics / 3 | - | public |
| radio | Libre Space Foundation SatNOGS COMMS | uhf_radio | avionics / 4 | - | public |
| xtx | EnduroSat X-band Transmitter (2019) | xband_tx | payload / 1 | - | public |
| wheels | CubeSpace CubeWheel Gen 2 CW0017 | reaction_wheel | wheel bracket | - | public |
| sun | SolarMEMS nanoSSOC-D60 | sun_sensor | side panels | - | public |
| antenna | ISISPACE AntS deployable antenna system | antenna | +Z end | - | public |
| tray | GenCube Unit tray | mechanical_adapter | payload bay | - | public |

## Stack order and slot plan

### Stack avionics

Order as the mission gives it: obc, adcs, mtq, radio. Order by rule: adcs, obc, mtq, radio.

| Position | Designator | Pitches | Height from | Adapter | Height (mm) | From reference end (mm) |
|---|---|---|---|---|---|---|
| 1 | obc | 1 | assumed one pitch | computer blank | 28.60 | 5.00 |
| 2 | adcs | 1 | assumed one pitch | computer blank | 28.60 | 33.60 |
| 3 | mtq | 1 | assumed one pitch | no adapter | 15.00 | 62.20 |
| 4 | radio | 1 | assumed one pitch | load-board blank | 28.60 | 77.20 |

Stack length 100.40 mm between the inner faces of the end adapters, in column 0. The mechanical check (gencube mech check-stack) states the same length.

### Stack payload

Order as the mission gives it: xtx. Order by rule: xtx.

| Position | Designator | Pitches | Height from | Adapter | Height (mm) | From reference end (mm) |
|---|---|---|---|---|---|---|
| 1 | xtx | 1 | assumed one pitch | no adapter | 15.00 | 5.00 |

Stack length 14.60 mm between the inner faces of the end adapters, in column 1. The mechanical check (gencube mech check-stack) states the same length.

### Stack power

Order as the mission gives it: battery, eps. Order by rule: battery, eps.

| Position | Designator | Pitches | Height from | Adapter | Height (mm) | From reference end (mm) |
|---|---|---|---|---|---|---|
| 1 | battery | 1 | assumed one pitch | no adapter | 15.00 | 105.40 |
| 2 | eps | 1 | assumed one pitch | no adapter | 15.00 | 120.40 |

Stack length 29.60 mm between the inner faces of the end adapters, in column 0. The mechanical check (gencube mech check-stack) states the same length.

Rail length 366.0 mm, usable inside 346.0 mm, payload length 150.0 mm.

| Column | Stacks (mm) | Payload (mm) | Margin (mm) | Fits |
|---|---|---|---|---|
| 0 | 130.00 | 0.0 | 216.00 | yes |
| 1 | 14.60 | 150.0 | 181.40 | yes |

## Stack check of the bare boards

### Stack power

Pins in use: -.

- [warning] eps: no stack pin table is loaded, so its pins were not checked.

### Stack avionics

Pins in use: agreement: 10, used by one board: 43, conflict: 12.

- [error] H1-7: different signals. obc has GPIO (GPIO_0), radio has UART_RX (UART_C_FROM_BUS).
- [error] H1-8: different signals. obc has GPIO (GPIO_1), radio has UART_RX (UART_D_FROM_BUS).
- [error] H1-9: different signals. obc has GPIO (GPIO_2), radio has SPI_CS (SPI_A_CS).
- [error] H1-11: different signals. obc has GPIO (GPIO_3), radio has SPI_SCK (SPI_A_CLK).
- [error] H1-12: different signals. obc has GPIO (GPIO_7), radio has SPI_MISO (SPI_A_MISO).
- [error] H1-45: power against ground. obc has P3V3 (VCC_3V3), adcs has GND (GND).
- [error] H1-46: power against ground. obc has P3V3 (VCC_3V3), adcs has GND (GND).
- [error] H2-3: different signals. obc has GPIO (GPIO_4), adcs has CAN_B_H (CAN2+).
- [error] H2-11: power against signal. obc has SPI_MOSI (SPI_0_MOSI), radio has VBAT (VBAT_2).
- [error] H2-12: power against signal. obc has SPI_SCK (SPI_0_CLK), radio has VBAT (VBAT_1).
- [error] H2-49: power against signal. obc has I2C_A_SDA (I2C_1_SDA), adcs has P_OTHER (EPS_12V_SU).
- [error] H2-51: power against signal. obc has I2C_A_SCL (I2C_1_SCL), adcs has P_OTHER (EPS_5V_ADM).
- [warning] mtq: no stack pin table is loaded, so its pins were not checked.
- [note] obc needs an adapter (computer blank): 30 pin(s) to leave open, 12 hazardous.
- [note] adcs needs an adapter (computer blank): 17 pin(s) to leave open, 5 hazardous.
- [note] radio needs an adapter (load-board blank): 18 pin(s) to leave open, 7 hazardous.

### Stack payload

Pins in use: -.

- [warning] xtx: no stack pin table is loaded, so its pins were not checked.

The check above is of the boards as delivered, stacked without adapters. The adapter builds below leave every conflicting pin open.

## Adapter builds

| Designator | Blank | Status | Pins connected | Pins left open | Hazard pins | Links | To confirm |
|---|---|---|---|---|---|---|---|
| battery | no adapter | no stack connector | - | - | - | - | - |
| eps | no adapter | pin table needed | - | - | - | - | - |
| obc | computer blank | build proposed | 10 | 30 | H1-7, H1-8, H1-9, H1-11, H1-12, H1-45, H1-46, H2-3, H2-11, H2-12, H2-49, H2-51 | H1-45->H2-27 (L1), H1-46->H2-28 (L2) | - |
| adcs | computer blank | build proposed | 8 | 17 | H1-45, H1-46, H2-3, H2-49, H2-51 | - | - |
| mtq | no adapter | pin table needed | - | - | - | - | - |
| radio | load-board blank | build proposed | 12 | 18 | H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12 | - | - |
| xtx | no adapter | pin table needed | - | - | - | - | - |

### Adapter for obc (`spacelab.obdh2.gc-b`)

Connected (backbone function and pin, then the board pin where it differs): I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46, P3V3 H2-27->H1-45, P3V3 H2-28->H1-46
Left open: H1-7, H1-8, H1-9, H1-11, H1-12, H1-17, H1-18, H1-19, H1-20, H1-29, H1-30, H1-31, H1-32, H1-35, H1-37, H1-39, H1-40, H1-45, H1-46, H2-3, H2-4, H2-8, H2-11, H2-12, H2-13, H2-14, H2-35, H2-36, H2-49, H2-51
Open pins that could be brought out, by port class: P1: H2-49, H2-51; P4: H1-17, H1-19; P8: H1-35, H1-37, H1-39, H1-40, H2-11, H2-12, H2-13, H2-14

Checks before first power-on:

1. Check the board's pin table against the vendor document before the adapter is built.
2. Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.
3. Before the catalogue board is fitted: power the stack with the adapter alone and measure 5 V, 3.3 V and the battery bus at the adapter's board-side pins. Every pin that is not mapped must read open.
4. Measure each hazard pin open between the board side and the backbone side: H1-7, H1-8, H1-9, H1-11, H1-12, H1-45, H1-46, H2-3, H2-11, H2-12, H2-49, H2-51.
5. Check each link for continuity and the unlinked side for isolation: H1-45->H2-27, H1-46->H2-28.
6. With power off, measure the resistance from SDA and from SCL to 3.3 V on the assembled stack; it must match one pull-up set.
7. Measure resistance and capacitance from the board's mounting holes to 0 V before it goes on conductive spacers.

### Adapter for adcs (`acubesat.obc-adcs.v2-5.gc-b`)

Connected (backbone function and pin, then the board pin where it differs): CAN_A_L H1-1, CAN_A_H H1-3, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32
Left open: H1-45, H1-46, H1-47, H1-48, H1-49, H1-50, H1-52, H2-1, H2-3, H2-17, H2-18, H2-19, H2-20, H2-47, H2-48, H2-49, H2-51
Open pins that could be brought out, by port class: P3: H2-1, H2-3; P4: H2-17, H2-18, H2-19, H2-20

Checks before first power-on:

1. Check the board's pin table against the vendor document before the adapter is built.
2. Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.
3. Before the catalogue board is fitted: power the stack with the adapter alone and measure 5 V, 3.3 V and the battery bus at the adapter's board-side pins. Every pin that is not mapped must read open.
4. Measure each hazard pin open between the board side and the backbone side: H1-45, H1-46, H2-3, H2-49, H2-51.
5. With power off, measure the resistance from SDA and from SCL to 3.3 V on the assembled stack; it must match one pull-up set.
6. With power off, measure about 60 ohm between CAN high and CAN low on the assembled stack (two 120 ohm terminators).
7. Measure resistance and capacitance from the board's mounting holes to 0 V before it goes on conductive spacers.

### Adapter for radio (`libre-space.satnogs-comms.v0-3.gc-b`)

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
| adcs | stack | not known | - | not known |
| radio | stack | not known | - | not known |

Pull-up sets: 1 needed; fitted on -; not known or selectable on obc, adcs, radio; proposed place obc.
- obc: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.
- adcs: set to not fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.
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
| adcs | stack | not known | 1 | not known |
| radio | stack | not known | 2 | not known |

Terminators: 2 needed; fitted on -; not known or selectable on adcs, radio; proposed places adcs, radio.
- adcs: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.
- radio: set to fitted. No option is recorded for it, so this is a link change or rework to agree with the maker.

## Harness plan

| Harness | From | To | Class | Port | Class from | Pin data | Harness key (part, variant, revision, port) |
|---|---|---|---|---|---|---|---|
| W-wheels-port1 | obc | wheels | P3 | CAN node port | default of the category | define or upload | cubespace.cubewheel-gen-2-cw0017/-/-/port1 |
| W-sun-port1 | obc | sun | P5 | Analogue sensor port | default of the category | define or upload | solarmems.nanossoc-d60/-/-/port1 |
| W-antenna-rf | obc | antenna | - | coaxial cable | coaxial cable | define or upload | isispace.ants-deployable-antenna-system/-/-/rf |
| W1 | obc | payload | P3 | CAN node port | mission harness list | define or upload | mission/W1 |
| W2 | xtx | payload | P8 | High-speed payload data link | mission harness list | define or upload | mission/W2 |
| W-inhibits | switches | eps | - | Remove-before-flight, separation and kill switch lines go by harness to the power system. No adapter carries an inhibit function (owner ruling). | owner ruling | define or upload | gomspace.nanopower-p60-dock/-/-/inhibits |

### Link between stacks

Proposed link between stacks: power as a star from the stack that holds the power system; I2C, CAN and the shutdown line as a chain through the stacks in name order, with the two CAN terminators at the ends of the chain; the debug port from the computer's stack to the access port.

| Harness | Kind | From | To | Carries |
|---|---|---|---|---|
| L-avionics-payload | data chain | avionics | payload | I2C_A, I2C_B, CAN_A, CAN_B, SHUTDOWN |
| L-payload-power | data chain | payload | power | I2C_A, I2C_B, CAN_A, CAN_B, SHUTDOWN |
| P-power-avionics | power | power | avionics | VBAT, P5V, P3V3, GND |
| P-power-payload | power | power | payload | VBAT, P5V, P3V3, GND |
| L-debug | debug port | avionics | access port | DEBUG_PORT |

The link must carry: CORE (pins not decided); CAN_B (pins not decided); SHUTDOWN (pins not decided); DEBUG_PORT (pins not decided).

## Mass

| Item | Quantity | Mass each (g) | Confidence |
|---|---|---|---|
| battery | 1 | 500.0 | second hand |
| eps | 1 | 80.0 | extracted |
| obc | 1 | not known | unknown |
| adcs | 1 | not known | unknown |
| mtq | 1 | not known | unknown |
| radio | 1 | not known | unknown |
| xtx | 1 | not known | unknown |
| wheels | 3 | 60.0 | extracted |
| sun | 4 | 6.2 | extracted |
| antenna | 1 | 89.0 | extracted |
| tray | 1 | not known | unknown |
| Adapters (3) | 3 | 25.0 | assumed |
| Payload | 1 | 2500.0 | - |
| Harness and fasteners allowance | - | 172.4 | assumed |
| **Total** | - | **3621.2** | lower bound |

| Against | Limit (kg) | Margin (kg) | Fits | Confidence |
|---|---|---|---|---|
| CubeSat Design Specification Rev 14.1 | 12.00 | 8.379 | unknown (lower bound 3.621 kg) | confirmed |
| Exolaunch EXOpod Nova, 6U slot | 14.00 | 10.379 | unknown (lower bound 3.621 kg) | confirmed |
| Exolaunch EXOpod Nova, 6U XL slot | 16.00 | 12.379 | unknown (lower bound 3.621 kg) | confirmed |
| Voyager (Nanoracks) DoubleWide deployer, 6U, ISS deployment | 12.00 | 8.379 | unknown (lower bound 3.621 kg) | second hand |
| JAXA J-SSOD, W6U at 340.5 mm, ISS deployment | 10.20 | 6.579 | unknown (lower bound 3.621 kg) | confirmed |
| JAXA J-SSOD, W6U at 366.0 mm, ISS deployment | 10.80 | 7.179 | unknown (lower bound 3.621 kg) | confirmed |
| Rocket Lab (Planetary Systems) Canisterized Satellite Dispenser, 6U | not known | - | not known | unknown |
| ISISPACE DuoPack, 6U | 12.00 | 8.379 | unknown (lower bound 3.621 kg) | second hand |

### Centre of gravity

Estimate from the geometric centre, X, Y, Z in mm: 28.8, 0.0, 55.9.

Centre-of-gravity estimate: each stack board is a point mass at the middle of its slot, on the axis of its stack column; position 1 sits at the -Z end of the usable length; the payload sits at the +Z end; a unit outside the stacks with no known position is placed at the geometric centre. This is a first estimate to be replaced by the CAD mass properties.

| Against | Limit either way (mm) | Fits |
|---|---|---|
| cds | 45.0, 20.0, 70.0 | yes |
| exolaunch-nova | 45.0, 20.0, 70.0 | yes |
| exolaunch-nova-xl | 45.0, 20.0, 70.0 | yes |
| nanoracks-doublewide | 50.0, 30.0, 80.0 | yes |
| jssod-w6u-340 | not known | not known |
| jssod-w6u-366 | not known | not known |
| csd | not known | not known |
| isispace | not known | not known |

## Power by mode

Power drawn by mode, from the mission's mode table and, where the table is silent, from the load each part record gives. Generation and battery sizing belong to the power analysis.

| Mode | Duty | battery | eps | obc | adcs | mtq | radio | xtx | wheels | sun | payload | Total (W) | Battery bus (A / limit) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Safe | 0.05 | 0.10 | 0.50 | 0.40 | 0.50 | 0.20 | 0.30 | 0.00 | 0.00 | 0.80 | ? | 2.80 + | - |
| Nominal | 0.70 | 0.10 | 0.50 | 0.40 | 0.80 | 0.60 | 0.30 | 0.00 | 2.70 | 0.80 | ? | 6.20 + | - |
| Imaging | 0.15 | 0.10 | 0.50 | 0.40 | 0.90 | 0.60 | 0.30 | 0.00 | 4.50 | 0.80 | 8.00 | 16.10 | - |
| Downlink | 0.10 | 0.10 | 0.50 | 0.40 | 0.90 | 0.60 | 4.00 | 12.00 | 4.50 | 0.80 | ? | 23.80 + | - |

Orbit average: 9.28 W.

Battery bus current is checked against 2.0 A per stack pin (assumed).

## Payload against contract 6u-gc-b

| Item | Payload | Contract | Fits |
|---|---|---|---|
| payload mass | 2500 | 4000 | yes |
| payload envelope | [190, 96, 150] | [200, 96, 150] | yes |
| data interfaces (port classes) | ['P3', 'P8'] | ['P1', 'P2', 'P3', 'P7', 'P8'] | yes |
| thermal class | T2 | T2 | yes |
| largest payload power in a mode, against the contract's orbit-average total | 8.0 | 12.0 | not known |

## Thermal classes

The T0, T1 and T3 capacities are assumed values. They rest on a stack joint conductance that has not been measured for the product-line spacer; published values run from 0.05 to 1.04 W/K. Treat a pass as provisional until the joint is measured in vacuum.

Dissipation is the orbit average of each unit.

### Stack power

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| battery | not known | 0.10 | - | - |
| eps | not known | 0.50 | - | - |

### Stack avionics

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| obc | not known | 0.40 | - | - |
| adcs | not known | 0.81 | - | - |
| mtq | not known | 0.58 | - | - |
| radio | not known | 0.67 | - | - |

### Stack payload

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| xtx | not known | 1.20 | - | - |

### Units outside the stacks

| Designator | Class | Dissipation (W) | Capacity (W) | Fits |
|---|---|---|---|---|
| wheels | not known | 3.02 | - | - |
| sun | not known | 0.80 | - | - |
| antenna | not known | not known | - | - |

## Grounding classes

One ground reference point on the power system, strapped to the structure. Every other board or unit is isolated from the structure or tied to it through a resistor and capacitor.

| Class | Units |
|---|---|
| not known | battery, eps, obc, adcs, mtq, radio, xtx, wheels, sun, antenna |

## Export status

Reference designs avoid parts that need an export permit: propulsion, GNSS receivers that need a permit, and star trackers of 20 arcsec or better. Such parts may be in a mission; they are flagged here, and only vendor-published values are recorded for them.

No part is flagged.

> The regulatory, licensing and export information in this report is not guaranteed and must be checked with the authority concerned.

## Completeness

**The design is INCOMPLETE: 107 item(s) to define or upload across 11 part(s).**

- **gomspace.nanopower-bpx** (battery)
  - pin tables: define or upload: pin tables of the other connectors; held in: NanoPower BPX Datasheet; ask the maker for it
  - electrical limits: define or upload: voltage ranges and current limits; held in: NanoPower BPX Datasheet; ask the maker for it
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: NanoPower BPX Datasheet; ask the maker for it
  - command set: define or upload: command and telemetry list; held in: NanoPower BPX Datasheet; ask the maker for it
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: NanoPower BPX Datasheet; ask the maker for it
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: NanoPower BPX Datasheet; ask the maker for it
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: NanoPower BPX Datasheet; ask the maker for it
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
  - define or upload: thermal interface class T0 to T4 (thermal.thermal_class)
  - define or upload: grounding class (grounding.grounding_class)
- **gomspace.nanopower-p60-dock** (eps)
  - pin tables: define or upload: stack connector pin table; held in: Option Sheet NanoPower P60 Dock; published on the maker's site
  - electrical limits: define or upload: voltage ranges and current limits; held in: Option Sheet NanoPower P60 Dock; published on the maker's site
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: Option Sheet NanoPower P60 Dock; published on the maker's site
  - command set: define or upload: command and telemetry list; held in: Option Sheet NanoPower P60 Dock; published on the maker's site
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: Option Sheet NanoPower P60 Dock; published on the maker's site
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: Option Sheet NanoPower P60 Dock; published on the maker's site
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: Option Sheet NanoPower P60 Dock; published on the maker's site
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
- **acubesat.obc-adcs.v2-5** (adcs)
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
- **endurosat.x-band-transmitter-2019** (xtx)
  - pin tables: define or upload: stack connector pin table; held in: EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex; published on the maker's site
  - electrical limits: define or upload: voltage ranges and current limits; held in: EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex; published on the maker's site
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex; published on the maker's site
  - command set: define or upload: command and telemetry list; held in: EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex; published on the maker's site
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex; published on the maker's site
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex; published on the maker's site
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex; published on the maker's site
  - define or upload: tallest component above and below the board (mechanical.height_above_mm, height_below_mm)
  - define or upload: mass (mechanical.mass)
  - define or upload: thermal interface class T0 to T4 (thermal.thermal_class)
  - define or upload: grounding class (grounding.grounding_class)
- **cubespace.cubewheel-gen-2-cw0017** (wheels)
  - pin tables: define or upload: pin tables of the other connectors; held in: CubeSpace Gen 2 actuators brochure; published on the maker's site
  - electrical limits: define or upload: voltage ranges and current limits; held in: CubeSpace Gen 2 actuators brochure; published on the maker's site
  - grounding: define or upload: grounding scheme and mounting-hole tie; held in: CubeSpace Gen 2 actuators brochure; published on the maker's site
  - command set: define or upload: command and telemetry list; held in: CubeSpace Gen 2 actuators brochure; published on the maker's site
  - mechanical drawing: define or upload: dimensioned drawing with component heights; held in: CubeSpace Gen 2 actuators brochure; published on the maker's site
  - thermal limits: define or upload: temperature ranges and dissipation by mode; held in: CubeSpace Gen 2 actuators brochure; published on the maker's site
  - inhibits: define or upload: wiring of the kill, remove-before-flight and separation switches; held in: CubeSpace Gen 2 actuators brochure; published on the maker's site
  - define or upload: ports of the unit with their port class and connector (ports)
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

## All findings

- [warning] (general) Profile GC-B leaves the battery class undecided, so the battery bus voltage and current were not checked. Pass --battery-class to try one.
- [warning] (adapters) eps: no stack pin table is loaded, so no adapter build can be proposed. Upload the pin table.
- [warning] (adapters) adcs: no supply input reaches a backbone rail with this adapter build. Its supply pins stay open and the part record does not say which rail feeds them: H1-47 (EPS_3V3_ADCS), H1-48 (EPS_3V3_SU), H1-49 (EPS_3V3_OBC), H1-50 (EPS_3V3_RW), H1-52 (EPS_5V_SU), H2-47 (EPS_5V_PANELS), H2-48 (EPS_5V_ADM), H2-49 (EPS_12V_SU), H2-51 (EPS_5V_ADM). The design is incomplete until that is defined.
- [warning] (adapters) mtq: no stack pin table is loaded, so no adapter build can be proposed. Upload the pin table.
- [warning] (adapters) Stack avionics: the bare stack has 12 pin error(s). The proposed adapters leave those pins open; no bare board may be stacked before its adapter is fitted.
- [warning] (adapters) xtx: no stack pin table is loaded, so no adapter build can be proposed. Upload the pin table.
- [warning] (buses) I2C-A: the I2C address of obc is not recorded.
- [warning] (buses) I2C-A: the I2C address of adcs is not recorded.
- [warning] (buses) I2C-A: the I2C address of radio is not recorded.
- [warning] (buses) I2C-A: 0 pull-up set(s) known fitted (-), 1 needed; not known or selectable on obc, adcs, radio. Proposed place: obc.
- [warning] (buses) I2C-B: the I2C address of radio is not recorded.
- [warning] (buses) I2C-B: 0 pull-up set(s) known fitted (-), 1 needed; not known or selectable on radio. Proposed place: radio.
- [warning] (buses) CAN-A: 0 terminator(s) known fitted (-), 2 needed; not known or selectable on adcs, radio. Proposed places: adcs, radio.
- [warning] (harness) Profile GC-B has not fixed the connector and pins of the link between stacks for: CORE, CAN_B, SHUTDOWN, DEBUG_PORT. The link harness is a plan, not a build.
- [warning] (budgets) Mass total is a lower bound: 6 part(s) have no recorded mass (obc, adcs, mtq, radio, xtx, tray).
- [warning] (budgets) Mass against the limit of 12.0 kg: unknown. 3.62 kg is a lower bound while masses are missing; define or upload them.
- [warning] (budgets) The mission states no payload power for mode(s) safe, nominal, downlink; it is counted as unknown there, and the totals are lower bounds. Define it in the mode table, 0 W included.
- [warning] (budgets) Power totals are lower bounds: no load is known for payload.
- [warning] (thermal) No thermal class is recorded for adcs, antenna, battery, eps, mtq, obc, radio, sun, wheels, xtx; they are left out of the thermal sums.
- [warning] (grounding) Grounding class not known for battery, eps, obc, adcs, mtq, radio, xtx, wheels, sun, antenna. Measure hole-to-0 V resistance and capacitance at incoming inspection, then record the class.
- [warning] (completeness) The design rests on missing data: 107 item(s) to define or upload across 11 part(s).
- [note] (stack) Stack avionics: the mission's order (obc, adcs, mtq, radio) is used. The rule-based order would be adcs, obc, mtq, radio.
- [note] (stack) Height budget: 164.6 mm used of 346.0 mm usable.
- [note] (buses) CAN-A: adcs has no recorded node id; proposed id 1.
- [note] (buses) CAN-A: radio has no recorded node id; proposed id 2.
- [note] (budgets) Placed at the geometric centre for the centre-of-gravity estimate, for lack of a position: wheels, sun, antenna.
- [note] (payload) The values of contract 6u-gc-b are placeholders marked assumed; the analyses replace them.
- [note] (export) No part of the mission is in a category named by the export ruling or marked as controlled.

---

The regulatory, licensing and export information in this report is not guaranteed and must be checked with the authority concerned.
