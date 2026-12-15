# Envelope check

Mission: Engineering example 3U (eng-example-3u), baseline version 0.1, 3U, profile GC-A.

> This document rests on analysis and on values whose confidence is shown beside them. The platform is qualified only when a qualification unit has been built and tested.

The design looked up in each pre-analysed envelope. Inside the grid the tables give margins; outside it, the analysis needed is named. Rules quoted here are as recorded in the research notes and have to be checked against their source.

| Analysis | Result | Inside the grid |
|---|---|---|
| Orbit and eclipse geometry | meets | yes |
| Power generation and battery | meets | yes |
| Thermal: sink temperatures and thermal classes | does not meet | yes |
| Radio links | meets | yes |
| Orbital lifetime and disposal | unknown | yes |
| Radiation screening | analysis needed | yes |
| Stack structure | analysis needed | yes |

## Orbit and eclipse geometry

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbital period | 94.62 min |  |  | meets | derived |
| Longest eclipse | 35.32 min |  |  | meets | derived |
| Shortest eclipse | 34.47 min |  |  | meets | derived |
| Smallest absolute beta angle | 15.01 deg |  |  | meets | derived |
| Largest absolute beta angle | 25.15 deg |  |  | meets | derived |

## Power generation and battery

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbit-average generation on the least favourable day, against the orbit-average load with contingency | 5.78 W | 3.60 W | 60.48 % | meets | derived |
| Energy drawn in the longest eclipse, load with contingency and battery heater. Eclipse load 6.94 W: 1.9 W of loads, 2.28 W with contingency, plus 4.66 W of battery heater. | 4.54 Wh |  |  | meets | derived |
| Depth of discharge in the longest eclipse | 15.76 % | 30.00 % | 14.24 % | meets | extracted, not yet checked against the document |
| Battery bus current in the highest-power mode at the lowest bus voltage. Two bus pins at the profile's working pin current; the peak is taken at 6.0 V. | 2.63 A | 4.00 A | 51.90 % | meets | assumed |

## Thermal: sink temperatures and thermal classes

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Hot sink temperature with uncertainty | 24.71 degC |  |  | meets | assumed |
| Cold sink temperature with uncertainty | -41.57 degC |  |  | meets | assumed |
| eps: heater power to hold the battery above its charge limit. Sized against the cold sink with uncertainty, at the heater duty limit; 3.16 W against the cold sink without uncertainty. | 4.66 W |  |  | meets | assumed |
| eps (class T3): hot temperature at the low conductance | 27.38 degC | 45.00 degC | 12.62 K | meets | assumed |
| obc (class T0): orbit-average dissipation against the class capacity | 0.50 W | 1.00 W | 0.50 W | meets | assumed |
| obc (class T0): hot temperature at the low conductance | 31.38 degC | 85.00 degC | 48.62 K | meets | assumed |
| obc (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 31.4 degC (low conductance), 26.9 degC (high), 25.2 degC (optimistic). | -41.57 degC | -40.00 degC | -6.57 K | marginal | assumed |
| radio (class T0): orbit-average dissipation against the class capacity | 0.50 W | 1.00 W | 0.50 W | meets | assumed |
| radio (class T0): hot temperature at the low conductance | 31.38 degC | 85.00 degC | 48.62 K | meets | assumed |
| radio (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 31.4 degC (low conductance), 26.9 degC (high), 25.2 degC (optimistic). | -41.57 degC | -40.00 degC | -6.57 K | marginal | assumed |
| mtq (class T0): orbit-average dissipation against the class capacity | 0.42 W | 1.00 W | 0.58 W | meets | assumed |
| mtq (class T0): hot temperature at the low conductance | 30.31 degC | 70.00 degC | 34.69 K | meets | assumed |
| mtq (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 30.3 degC (low conductance), 26.6 degC (high), 25.1 degC (optimistic). | -41.57 degC | -40.00 degC | -6.57 K | marginal | assumed |
| stx (class T2): orbit-average dissipation against the class capacity | 0.95 W | 4.00 W | 3.05 W | meets | assumed |
| stx (class T2): hot temperature at the low conductance | 26.49 degC | 70.00 degC | 38.51 K | meets | assumed |
| stx (class T2): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 26.5 degC (low conductance), 24.8 degC (high), 24.8 degC (optimistic). | -41.57 degC | -20.00 degC | -26.57 K | does not meet | assumed |
| payload (class T1): orbit-average dissipation against the class capacity | 0.52 W | 4.00 W | 3.48 W | meets | assumed |
| payload (class T1): hot temperature at the low conductance | 27.14 degC | 40.00 degC | 7.86 K | meets | assumed |
| payload (class T1): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 27.1 degC (low conductance), 26.1 degC (high), 25.1 degC (optimistic). | -41.57 degC | -20.00 degC | -26.57 K | does not meet | assumed |

Still needed:

- Multi-node thermal analysis for the nadir attitude: the one-node sink does not give face temperatures.
- Thermal analysis for obc: the one-node envelope does not clear its temperature limits.
- Thermal analysis for radio: the one-node envelope does not clear its temperature limits.
- Copper-plane spreading check for mtq: a single part above 0.5 W on a class T0 board.
- Thermal analysis for mtq: the one-node envelope does not clear its temperature limits.
- Thermal analysis for stx: the one-node envelope does not clear its temperature limits.
- Thermal analysis for payload: the one-node envelope does not clear its temperature limits.

## Radio links

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Link ttc, downlink, UHF: margin at the minimum elevation | 5.83 dB | 3.00 dB | 2.83 dB | meets | assumed |
| Link ttc, uplink, UHF: margin at the minimum elevation | 24.08 dB | 3.00 dB | 21.08 dB | meets | assumed |
| Link data-down, downlink, S: margin at the minimum elevation | 13.97 dB | 3.00 dB | 10.97 dB | meets | assumed |

## Orbital lifetime and disposal

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Altitude against the limit above which active propulsion is required (D15). Rule as recorded in research note 02; check the text of the decision. | 500.00 km | 600.00 km | 100.00 km | meets | extracted, not yet checked against the document |
| Smallest body dimension (D9). Rule as recorded in research note 02; check the text of the decision. | 10.00 cm | 10.00 cm | 0.00 cm | meets | extracted, not yet checked against the document |
| Decay time in the low activity case against the disposal limit (D10). Decay time: 15.9 a (low activity), 3.3 a (mean), 1.3 a (high), for a ballistic coefficient of 55.7 kg/m2. | 15.88 a | 5.00 a | -10.88 a | marginal | assumed |
| Probability of successful disposal required (D11). Natural decay does not depend on the spacecraft working. The filing still has to argue the figure; this check only reports whether the decay time meets the limit. | 90.00 % |  |  | unknown | extracted, not yet checked against the document |
| Decay time in the high activity case against the planned mission life. A spacecraft that decays early does not complete its mission. Decay time in the mean activity case: 3.3 a. | 1.33 a | 2.00 a | -0.67 a | marginal | assumed |

Still needed:

- Check the disposal rules against the text of Decision SMSE-009-26.
- Disposal analysis: natural decay does not meet the limit in the low activity case. Options are a lower orbit, a drag device, or a waiver request under the decision.

## Radiation screening

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Annual dose estimate. Engineering estimate, uncertain by a factor of about three either way. | 2.00 krad/a |  |  | meets | assumed |
| Mission dose with design margin against the screening tolerance. Engineering estimate, uncertain by a factor of about three either way. | 8.00 krad | 5.00 krad | -37.50 % | analysis needed | assumed |

Still needed:

- Dose analysis with a trapped-particle and solar-proton tool for the mission orbit.

## Stack structure

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Stack main: margin of safety of a rod in bending, rods only | 0.85 | 0.00 | 0.85 | meets | assumed |
| Stack main: margin of safety of a rod in tension | 38.41 | 0.00 | 38.41 | meets | assumed |
| Stack main: first lateral mode with spacers | 254.81 Hz | 150.00 Hz | 104.81 Hz | marginal | assumed |
| Stack main: first mode of the heaviest board. Lower bound from a plate on four corner supports; tests of real boards gave 270 to 500 Hz. | 98.68 Hz |  |  | meets | assumed |
| Stack main: board deflection margin at the qualification envelope | -0.88 | 0.00 | -0.88 | analysis needed | assumed |

Still needed:

- Stack main: first lateral mode 102 Hz for the rods alone (255 Hz with clamped spacers) against a target of 150 Hz. Add a mid-stack tie, or show by modal test that the spacers act with the rods.
- Stack main: the board deflection exceeds the Steinberg allowable at the qualification envelope. Add a centre support or stiffener, move large parts away from the board centre, or confirm by test.

---

The envelope tables behind this document are analysis. They do not replace the qualification unit, its tests, or the launch provider's own review.

Notice: the information on rules, licences and export in this document is not guaranteed. Check it with the authority concerned. Filings and safety documents produced from it are drafts for the regulator or the launch provider to assess.

Generated by GenCube (gencube.generate) from the mission file, the engineering file and the catalogue.
