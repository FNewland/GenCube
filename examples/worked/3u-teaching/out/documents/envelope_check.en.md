# Envelope check

Mission: GenCube worked example: 3U teaching mission (worked-3u-teaching), baseline version 0.1, 3U, profile GC-A.

> This document rests on analysis and on values whose confidence is shown beside them. The platform is qualified only when a qualification unit has been built and tested.

The design looked up in each pre-analysed envelope. Inside the grid the tables give margins; outside it, the analysis needed is named. Rules quoted here are as recorded in the research notes and have to be checked against their source.

| Analysis | Result | Inside the grid |
|---|---|---|
| Orbit and eclipse geometry | meets | yes |
| Power generation and battery | does not meet | yes |
| Thermal: sink temperatures and thermal classes | does not meet | yes |
| Radio links | meets | yes |
| Orbital lifetime and disposal | marginal | yes |
| Radiation screening | meets | yes |
| Stack structure | analysis needed | yes |

## Orbit and eclipse geometry

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbital period | 93.59 min |  |  | meets | derived |
| Longest eclipse | 35.51 min |  |  | meets | derived |
| Shortest eclipse | 34.72 min |  |  | meets | derived |
| Smallest absolute beta angle | 15.09 deg |  |  | meets | derived |
| Largest absolute beta angle | 25.10 deg |  |  | meets | derived |

## Power generation and battery

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbit-average generation on the least favourable day, against the orbit-average load with contingency | 3.30 W | 3.47 W | -4.99 % | does not meet | derived |
| Energy drawn in the longest eclipse, load with contingency and battery heater. Eclipse load 6.41 W: 1.5 W of loads, 1.8 W with contingency, plus 4.61 W of battery heater. | 4.22 Wh |  |  | meets | derived |
| Depth of discharge in the longest eclipse | 14.65 % | 30.00 % | 15.35 % | meets | extracted, not yet checked against the document |
| Battery bus current in the highest-power mode at the lowest bus voltage. Two bus pins at the profile's working pin current; the peak is taken at 6.0 V. | 1.15 A | 4.00 A | 247.83 % | meets | assumed |

## Thermal: sink temperatures and thermal classes

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Hot sink temperature with uncertainty | 24.53 degC |  |  | meets | assumed |
| Cold sink temperature with uncertainty | -41.14 degC |  |  | meets | assumed |
| eps: heater power to hold the battery above its charge limit. Sized against the cold sink with uncertainty, at the heater duty limit; 3.11 W against the cold sink without uncertainty. | 4.61 W |  |  | meets | assumed |
| eps (class T3): hot temperature at the low conductance | 28.53 degC | 45.00 degC | 11.47 K | meets | assumed |
| obc (class T0): orbit-average dissipation against the class capacity | 0.80 W | 1.00 W | 0.20 W | meets | assumed |
| obc (class T0): hot temperature at the low conductance | 35.13 degC | 85.00 degC | 44.87 K | meets | assumed |
| obc (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 35.1 degC (low conductance), 28.1 degC (high), 25.3 degC (optimistic). | -41.14 degC | -40.00 degC | -6.14 K | marginal | assumed |
| mtq (class T0): orbit-average dissipation against the class capacity | 0.58 W | 1.00 W | 0.42 W | meets | assumed |
| mtq (class T0): hot temperature at the low conductance | 32.26 degC | 70.00 degC | 32.74 K | meets | assumed |
| mtq (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 32.3 degC (low conductance), 27.1 degC (high), 25.1 degC (optimistic). | -41.14 degC | -40.00 degC | -6.14 K | marginal | assumed |
| radio (class T0): orbit-average dissipation against the class capacity | 0.77 W | 1.00 W | 0.23 W | meets | assumed |
| radio (class T0): hot temperature at the low conductance | 34.80 degC | 85.00 degC | 45.20 K | meets | assumed |
| radio (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 34.8 degC (low conductance), 28.0 degC (high), 25.3 degC (optimistic). | -41.14 degC | -40.00 degC | -6.14 K | marginal | assumed |
| sun (class unknown). No thermal class is recorded for this part. |  |  |  | unknown | derived |
| payload (class T1): orbit-average dissipation against the class capacity | 0.25 W | 4.00 W | 3.75 W | meets | assumed |
| payload (class T1): hot temperature at the low conductance | 25.71 degC | 40.00 degC | 9.29 K | meets | assumed |
| payload (class T1): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 25.7 degC (low conductance), 25.2 degC (high), 24.7 degC (optimistic). | -41.14 degC | -20.00 degC | -26.14 K | does not meet | assumed |
| adapters (class T0): orbit-average dissipation against the class capacity | 0.00 W | 1.00 W | 1.00 W | meets | assumed |
| adapters (class T0): hot temperature at the low conductance. No operating range is recorded; predicted 24.5 degC at the low conductance, 24.5 degC at the high one, 24.5 degC in the optimistic case. | 24.53 degC |  |  | unknown | assumed |
| adapters (class T0): cold temperature. No operating range is recorded; predicted 24.5 degC at the low conductance, 24.5 degC at the high one, 24.5 degC in the optimistic case. | -41.14 degC |  |  | unknown | assumed |

Still needed:

- Multi-node thermal analysis for the nadir attitude: the one-node sink does not give face temperatures.
- Copper-plane spreading check for obc: a single part above 0.5 W on a class T0 board.
- Thermal analysis for obc: the one-node envelope does not clear its temperature limits.
- Copper-plane spreading check for mtq: a single part above 0.5 W on a class T0 board.
- Thermal analysis for mtq: the one-node envelope does not clear its temperature limits.
- Copper-plane spreading check for radio: a single part above 0.5 W on a class T0 board.
- Thermal analysis for radio: the one-node envelope does not clear its temperature limits.
- Assign a thermal class to sun.
- Thermal analysis for payload: the one-node envelope does not clear its temperature limits.

## Radio links

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Link ttc, downlink, UHF: margin at the minimum elevation | 6.50 dB | 3.00 dB | 3.50 dB | meets | assumed |
| Link ttc, uplink, UHF: margin at the minimum elevation | 24.74 dB | 3.00 dB | 21.74 dB | meets | assumed |
| Link data-down, downlink, S: margin at the minimum elevation | 14.64 dB | 3.00 dB | 11.64 dB | meets | assumed |

## Orbital lifetime and disposal

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Altitude against the limit above which active propulsion is required (D15). Rule as recorded in research note 02; check the text of the decision. | 450.00 km | 600.00 km | 150.00 km | meets | extracted, not yet checked against the document |
| Smallest body dimension (D9). Rule as recorded in research note 02; check the text of the decision. | 10.00 cm | 10.00 cm | 0.00 cm | meets | extracted, not yet checked against the document |
| Decay time in the low activity case against the disposal limit (D10). Decay time: 4.0 a (low activity), 1.0 a (mean), 0.5 a (high), for a ballistic coefficient of 40.9 kg/m2. | 3.99 a | 5.00 a | 1.01 a | meets | assumed |
| Probability of successful disposal required (D11). Natural decay does not depend on the spacecraft working. The filing still has to argue the figure; this check only reports whether the decay time meets the limit. | 90.00 % |  |  | meets | extracted, not yet checked against the document |
| Decay time in the high activity case against the planned mission life. A spacecraft that decays early does not complete its mission. Decay time in the mean activity case: 1.0 a. | 0.45 a | 0.50 a | -0.05 a | marginal | assumed |

Still needed:

- Check the disposal rules against the text of Decision SMSE-009-26.

## Radiation screening

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Annual dose estimate. Engineering estimate, uncertain by a factor of about three either way. | 1.40 krad/a |  |  | meets | assumed |
| Mission dose with design margin against the screening tolerance. Engineering estimate, uncertain by a factor of about three either way. | 1.40 krad | 5.00 krad | 257.14 % | meets | assumed |

## Stack structure

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Stack main: margin of safety of a rod in bending, rods only | 1.77 | 0.00 | 1.77 | meets | assumed |
| Stack main: margin of safety of a rod in tension | 48.26 | 0.00 | 48.26 | meets | assumed |
| Stack main: first lateral mode with spacers | 374.50 Hz | 150.00 Hz | 224.50 Hz | marginal | assumed |
| Stack main: first mode of the heaviest board. Lower bound from a plate on four corner supports; tests of real boards gave 270 to 500 Hz. | 98.68 Hz |  |  | meets | assumed |
| Stack main: board deflection margin at the qualification envelope | -0.88 | 0.00 | -0.88 | analysis needed | assumed |

Still needed:

- Stack main: first lateral mode 150 Hz for the rods alone (374 Hz with clamped spacers) against a target of 150 Hz. Add a mid-stack tie, or show by modal test that the spacers act with the rods.
- Stack main: the board deflection exceeds the Steinberg allowable at the qualification envelope. Add a centre support or stiffener, move large parts away from the board centre, or confirm by test.

---

The envelope tables behind this document are analysis. They do not replace the qualification unit, its tests, or the launch provider's own review.

Notice: the information on rules, licences and export in this document is not guaranteed. Check it with the authority concerned. Filings and safety documents produced from it are drafts for the regulator or the launch provider to assess.

Generated by GenCube (gencube.generate) from the mission file, the engineering file and the catalogue.
