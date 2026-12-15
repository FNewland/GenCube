# Envelope check

Mission: Engineering example 6U (eng-example-6u), baseline version 0.1, 6U, profile GC-B.

> This document rests on analysis and on values whose confidence is shown beside them. The platform is qualified only when a qualification unit has been built and tested.

The design looked up in each pre-analysed envelope. Inside the grid the tables give margins; outside it, the analysis needed is named. Rules quoted here are as recorded in the research notes and have to be checked against their source.

| Analysis | Result | Inside the grid |
|---|---|---|
| Orbit and eclipse geometry | meets | yes |
| Power generation and battery | meets | yes |
| Thermal: sink temperatures and thermal classes | does not meet | yes |
| Radio links | analysis needed | no |
| Orbital lifetime and disposal | does not meet | yes |
| Radiation screening | does not meet | yes |
| Stack structure | analysis needed | yes |

## Orbit and eclipse geometry

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbital period | 95.65 min |  |  | meets | derived |
| Longest eclipse | 21.66 min |  |  | meets | derived |
| Shortest eclipse | 0.00 min |  |  | meets | derived |
| Smallest absolute beta angle | 58.97 deg |  |  | meets | derived |
| Largest absolute beta angle | 89.85 deg |  |  | meets | derived |

## Power generation and battery

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbit-average generation on the least favourable day, against the orbit-average load with contingency | 26.31 W | 8.64 W | 204.39 % | meets | derived |
| Energy drawn in the longest eclipse, load with contingency and battery heater. Eclipse load 9.1 W: 4.48 W of loads, 5.33 W with contingency, plus 3.78 W of battery heater. | 3.65 Wh |  |  | meets | derived |
| Depth of discharge in the longest eclipse | 4.74 % | 30.00 % | 25.26 % | meets | assumed |

Still needed:

- The battery voltage class of GC-B is undecided: redo the bus current check once it is fixed.

## Thermal: sink temperatures and thermal classes

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Hot sink temperature with uncertainty | 37.26 degC |  |  | meets | assumed |
| Cold sink temperature with uncertainty | -32.77 degC |  |  | meets | assumed |
| eps (class T0): orbit-average dissipation against the class capacity | 0.40 W | 1.00 W | 0.60 W | meets | assumed |
| eps (class T0): hot temperature at the low conductance | 42.60 degC | 85.00 degC | 37.40 K | meets | assumed |
| eps (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 42.6 degC (low conductance), 39.0 degC (high), 37.6 degC (optimistic). | -32.77 degC | -35.00 degC | -2.77 K | marginal | assumed |
| batt: heater power to hold the battery above its charge limit. Sized against the cold sink with uncertainty, at the heater duty limit; 2.28 W against the cold sink without uncertainty. | 3.78 W |  |  | meets | assumed |
| batt (class T3): hot temperature at the low conductance | 37.26 degC | 45.00 degC | 2.74 K | meets | assumed |
| obc (class T0): orbit-average dissipation against the class capacity | 0.60 W | 1.00 W | 0.40 W | meets | assumed |
| obc (class T0): hot temperature at the low conductance | 45.26 degC | 85.00 degC | 34.74 K | meets | assumed |
| obc (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 45.3 degC (low conductance), 39.9 degC (high), 37.8 degC (optimistic). | -32.77 degC | -30.00 degC | -7.77 K | marginal | assumed |
| radio (class T0): orbit-average dissipation against the class capacity | 0.55 W | 1.00 W | 0.45 W | meets | assumed |
| radio (class T0): hot temperature at the low conductance | 44.62 degC | 60.00 degC | 10.38 K | meets | assumed |
| radio (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 44.6 degC (low conductance), 39.7 degC (high), 37.8 degC (optimistic). | -32.77 degC | -20.00 degC | -17.77 K | does not meet | assumed |
| adcs (class unknown). No thermal class is recorded for this part. |  |  |  | unknown | derived |
| stx (class T2): orbit-average dissipation against the class capacity | 1.35 W | 12.00 W | 10.65 W | meets | assumed |
| stx (class T2): hot temperature at the low conductance | 39.81 degC | 70.00 degC | 25.19 K | meets | assumed |
| stx (class T2): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 39.8 degC (low conductance), 37.4 degC (high), 37.4 degC (optimistic). | -32.77 degC | -20.00 degC | -17.77 K | does not meet | assumed |
| payload (class T2): orbit-average dissipation against the class capacity | 1.65 W | 12.00 W | 10.35 W | meets | assumed |
| payload (class T2): hot temperature at the low conductance | 40.38 degC | 40.00 degC | -5.38 K | marginal | assumed |
| payload (class T2): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 40.4 degC (low conductance), 37.5 degC (high), 37.5 degC (optimistic). | -32.77 degC | -20.00 degC | -17.77 K | does not meet | assumed |
| wheels (class T1): orbit-average dissipation against the class capacity | 1.15 W | 4.00 W | 2.85 W | meets | assumed |
| wheels (class T1): hot temperature at the low conductance | 42.69 degC | 60.00 degC | 12.31 K | meets | assumed |
| wheels (class T1): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 42.7 degC (low conductance), 40.4 degC (high), 38.2 degC (optimistic). | -32.77 degC | -20.00 degC | -17.77 K | does not meet | assumed |

Still needed:

- Multi-node thermal analysis for the sun_pointing attitude: the one-node sink does not give face temperatures.
- Thermal analysis for eps: the one-node envelope does not clear its temperature limits.
- Copper-plane spreading check for obc: a single part above 0.5 W on a class T0 board.
- Thermal analysis for obc: the one-node envelope does not clear its temperature limits.
- Copper-plane spreading check for radio: a single part above 0.5 W on a class T0 board.
- Thermal analysis for radio: the one-node envelope does not clear its temperature limits.
- Assign a thermal class to adcs.
- Thermal analysis for stx: the one-node envelope does not clear its temperature limits.
- Thermal analysis for payload: the one-node envelope does not clear its temperature limits.
- Thermal analysis for wheels: the one-node envelope does not clear its temperature limits.

## Radio links

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Link ttc, downlink, UHF: margin at the minimum elevation | 5.23 dB | 3.00 dB | 2.23 dB | meets | assumed |
| Link ttc, uplink, UHF: margin at the minimum elevation | 23.48 dB | 3.00 dB | 20.48 dB | meets | assumed |
| Link data-down, downlink, S: margin at the minimum elevation | 17.13 dB | 3.00 dB | 14.13 dB | meets | assumed |
| Link data-x, downlink, X: margin at the minimum elevation |  |  |  | analysis needed | derived |

Outside the grid on:

- link_case = X downlink (['uhf_down_yagi_x1', 'uhf_down_yagi_x4', 'uhf_up_yagi_x1', 'uhf_up_yagi_x4', 's_down_dish_2m4', 's_down_dish_3m7'])

Still needed:

- Link analysis for data-x (X, downlink): no reference case in the grid.

## Orbital lifetime and disposal

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Altitude against the limit above which active propulsion is required (D15). Rule as recorded in research note 02; check the text of the decision. | 550.00 km | 600.00 km | 50.00 km | meets | extracted, not yet checked against the document |
| Smallest body dimension (D9). Rule as recorded in research note 02; check the text of the decision. | 10.00 cm | 10.00 cm | 0.00 cm | meets | extracted, not yet checked against the document |
| Decay time in the low activity case against the disposal limit (D10). Decay time: 47.5 a (low activity), 8.4 a (mean), 3.0 a (high), for a ballistic coefficient of 60.3 kg/m2. | 47.53 a | 5.00 a | -42.53 a | does not meet | assumed |
| Probability of successful disposal required (D11). Natural decay does not depend on the spacecraft working. The filing still has to argue the figure; this check only reports whether the decay time meets the limit. | 90.00 % |  |  | unknown | extracted, not yet checked against the document |
| Decay time in the high activity case against the planned mission life. A spacecraft that decays early does not complete its mission. Decay time in the mean activity case: 8.4 a. | 3.01 a | 3.00 a | 0.01 a | meets | assumed |

Still needed:

- Check the disposal rules against the text of Decision SMSE-009-26.
- Disposal analysis: natural decay does not meet the limit in the low activity case. Options are a lower orbit, a drag device, or a waiver request under the decision.

## Radiation screening

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Annual dose estimate. Engineering estimate, uncertain by a factor of about three either way. | 2.70 krad/a |  |  | meets | assumed |
| Mission dose with design margin against the screening tolerance. Engineering estimate, uncertain by a factor of about three either way. | 16.20 krad | 5.00 krad | -69.14 % | does not meet | assumed |

Still needed:

- Dose analysis with a trapped-particle and solar-proton tool for the mission orbit.

## Stack structure

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Stack bus: margin of safety of a rod in bending, rods only | 1.12 | 0.00 | 1.12 | meets | assumed |
| Stack bus: margin of safety of a rod in tension | 36.76 | 0.00 | 36.76 | meets | assumed |
| Stack bus: first lateral mode with spacers | 326.40 Hz | 150.00 Hz | 176.40 Hz | marginal | assumed |
| Stack bus: first mode of the heaviest board. Lower bound from a plate on four corner supports; tests of real boards gave 270 to 500 Hz. | 86.00 Hz |  |  | meets | assumed |
| Stack bus: board deflection margin at the qualification envelope | -0.90 | 0.00 | -0.90 | analysis needed | assumed |
| Stack avionics: margin of safety of a rod in bending, rods only | 13.52 | 0.00 | 13.52 | meets | assumed |
| Stack avionics: margin of safety of a rod in tension | 153.99 | 0.00 | 153.99 | meets | assumed |
| Stack avionics: first lateral mode with spacers | 1 422.35 Hz | 150.00 Hz | 1 272.35 Hz | meets | assumed |
| Stack avionics: first mode of the heaviest board. Lower bound from a plate on four corner supports; tests of real boards gave 270 to 500 Hz. | 123.17 Hz |  |  | meets | assumed |
| Stack avionics: board deflection margin at the qualification envelope | -0.83 | 0.00 | -0.83 | analysis needed | assumed |

Still needed:

- Stack bus: first lateral mode 131 Hz for the rods alone (326 Hz with clamped spacers) against a target of 150 Hz. Add a mid-stack tie, or show by modal test that the spacers act with the rods.
- Stack bus: the board deflection exceeds the Steinberg allowable at the qualification envelope. Add a centre support or stiffener, move large parts away from the board centre, or confirm by test.
- Stack avionics: the board deflection exceeds the Steinberg allowable at the qualification envelope. Add a centre support or stiffener, move large parts away from the board centre, or confirm by test.

---

The envelope tables behind this document are analysis. They do not replace the qualification unit, its tests, or the launch provider's own review.

Notice: the information on rules, licences and export in this document is not guaranteed. Check it with the authority concerned. Filings and safety documents produced from it are drafts for the regulator or the launch provider to assess.

Generated by GenCube (gencube.generate) from the mission file, the engineering file and the catalogue.
