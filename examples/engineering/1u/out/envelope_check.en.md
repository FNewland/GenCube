# Envelope check

Mission: Engineering example 1U (eng-example-1u), baseline version 0.1, 1U, profile GC-A.

> This document rests on analysis and on values whose confidence is shown beside them. The platform is qualified only when a qualification unit has been built and tested.

The design looked up in each pre-analysed envelope. Inside the grid the tables give margins; outside it, the analysis needed is named. Rules quoted here are as recorded in the research notes and have to be checked against their source.

| Analysis | Result | Inside the grid |
|---|---|---|
| Orbit and eclipse geometry | meets | yes |
| Power generation and battery | does not meet | yes |
| Thermal: sink temperatures and thermal classes | does not meet | yes |
| Radio links | meets | yes |
| Orbital lifetime and disposal | marginal | yes |
| Radiation screening | analysis needed | yes |
| Stack structure | analysis needed | yes |

## Orbit and eclipse geometry

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbital period | 94.10 min |  |  | meets | derived |
| Longest eclipse | 35.42 min |  |  | meets | derived |
| Shortest eclipse | 34.59 min |  |  | meets | derived |
| Smallest absolute beta angle | 15.05 deg |  |  | meets | derived |
| Largest absolute beta angle | 25.12 deg |  |  | meets | derived |

## Power generation and battery

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Orbit-average generation on the least favourable day, against the orbit-average load with contingency | 1.18 W | 1.26 W | -6.31 % | does not meet | derived |
| Energy drawn in the longest eclipse, load with contingency and battery heater. Eclipse load 6.01 W: 1.05 W of loads, 1.26 W with contingency, plus 4.75 W of battery heater. | 3.94 Wh |  |  | meets | derived |
| Depth of discharge in the longest eclipse | 19.71 % | 30.00 % | 10.29 % | meets | assumed |
| Battery bus current in the highest-power mode at the lowest bus voltage. Two bus pins at the profile's working pin current; the peak is taken at 6.0 V. | 0.18 A | 4.00 A | 2 081.82 % | meets | assumed |

## Thermal: sink temperatures and thermal classes

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Hot sink temperature with uncertainty | 24.82 degC |  |  | meets | assumed |
| Cold sink temperature with uncertainty | -42.51 degC |  |  | meets | assumed |
| eps: heater power to hold the battery above its charge limit. Sized against the cold sink with uncertainty, at the heater duty limit; 3.25 W against the cold sink without uncertainty. | 4.75 W |  |  | meets | assumed |
| eps (class T3): hot temperature at the low conductance | 26.82 degC | 45.00 degC | 13.18 K | meets | assumed |
| obc (class T0): orbit-average dissipation against the class capacity | 0.34 W | 1.00 W | 0.66 W | meets | assumed |
| obc (class T0): hot temperature at the low conductance | 29.36 degC | 85.00 degC | 50.64 K | meets | assumed |
| obc (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 29.4 degC (low conductance), 26.3 degC (high), 25.1 degC (optimistic). | -42.51 degC | -40.00 degC | -7.51 K | marginal | assumed |
| radio (class T0): orbit-average dissipation against the class capacity | 0.48 W | 1.00 W | 0.52 W | meets | assumed |
| radio (class T0): hot temperature at the low conductance | 31.22 degC | 85.00 degC | 48.78 K | meets | assumed |
| radio (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 31.2 degC (low conductance), 27.0 degC (high), 25.3 degC (optimistic). | -42.51 degC | -40.00 degC | -7.51 K | marginal | assumed |
| payload (class T0): orbit-average dissipation against the class capacity | 0.08 W | 1.00 W | 0.92 W | meets | assumed |
| payload (class T0): hot temperature at the low conductance | 25.89 degC | 60.00 degC | 29.11 K | meets | assumed |
| payload (class T0): cold temperature. Cold figure taken at the sink, with no credit for the part's own heat. Hot range: 25.9 degC (low conductance), 25.2 degC (high), 24.9 degC (optimistic). | -42.51 degC | -20.00 degC | -27.51 K | does not meet | assumed |

Still needed:

- Thermal analysis for obc: the one-node envelope does not clear its temperature limits.
- Thermal analysis for radio: the one-node envelope does not clear its temperature limits.
- Thermal analysis for payload: the one-node envelope does not clear its temperature limits.

## Radio links

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Link ttc-down, downlink, UHF: margin at the minimum elevation | 6.16 dB | 3.00 dB | 3.16 dB | meets | assumed |
| Link ttc-up, uplink, UHF: margin at the minimum elevation | 24.41 dB | 3.00 dB | 21.41 dB | meets | assumed |

## Orbital lifetime and disposal

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Altitude against the limit above which active propulsion is required (D15). Rule as recorded in research note 02; check the text of the decision. | 475.00 km | 600.00 km | 125.00 km | meets | extracted, not yet checked against the document |
| Smallest body dimension (D9). Rule as recorded in research note 02; check the text of the decision. | 10.00 cm | 10.00 cm | 0.00 cm | meets | extracted, not yet checked against the document |
| Decay time in the low activity case against the disposal limit (D10). Decay time: 4.9 a (low activity), 1.1 a (mean), 0.5 a (high), for a ballistic coefficient of 29.9 kg/m2. | 4.90 a | 5.00 a | 0.10 a | meets | assumed |
| Probability of successful disposal required (D11). Natural decay does not depend on the spacecraft working. The filing still has to argue the figure; this check only reports whether the decay time meets the limit. | 90.00 % |  |  | meets | extracted, not yet checked against the document |
| Decay time in the high activity case against the planned mission life. A spacecraft that decays early does not complete its mission. Decay time in the mean activity case: 1.1 a. | 0.48 a | 1.00 a | -0.52 a | marginal | assumed |

Still needed:

- Check the disposal rules against the text of Decision SMSE-009-26.

## Radiation screening

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Annual dose estimate. Engineering estimate, uncertain by a factor of about three either way. | 2.90 krad/a |  |  | meets | assumed |
| Mission dose with design margin against the screening tolerance. Engineering estimate, uncertain by a factor of about three either way. | 5.80 krad | 5.00 krad | -13.74 % | analysis needed | assumed |

Still needed:

- Dose analysis with a trapped-particle and solar-proton tool for the mission orbit.

## Stack structure

| Check | Value | Limit | Margin | Result | Confidence |
|---|---|---|---|---|---|
| Stack main: margin of safety of a rod in bending, rods only | 8.23 | 0.00 | 8.23 | meets | assumed |
| Stack main: margin of safety of a rod in tension | 130.35 | 0.00 | 130.35 | meets | assumed |
| Stack main: first lateral mode with spacers | 854.67 Hz | 150.00 Hz | 704.67 Hz | meets | assumed |
| Stack main: first mode of the heaviest board. Lower bound from a plate on four corner supports; tests of real boards gave 270 to 500 Hz. | 139.56 Hz |  |  | meets | assumed |
| Stack main: board deflection margin at the qualification envelope | -0.80 | 0.00 | -0.80 | analysis needed | assumed |

Still needed:

- Stack main: the board deflection exceeds the Steinberg allowable at the qualification envelope. Add a centre support or stiffener, move large parts away from the board centre, or confirm by test.

---

The envelope tables behind this document are analysis. They do not replace the qualification unit, its tests, or the launch provider's own review.

Notice: the information on rules, licences and export in this document is not guaranteed. Check it with the authority concerned. Filings and safety documents produced from it are drafts for the regulator or the launch provider to assess.

Generated by GenCube (gencube.generate) from the mission file, the engineering file and the catalogue.
