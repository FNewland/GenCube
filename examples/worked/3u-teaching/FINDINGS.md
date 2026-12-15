# Worked example, 3U teaching mission: findings

Français : [FINDINGS.fr.md](FINDINGS.fr.md). How to run it: [RUN.md](RUN.md).

This page reads the files of `out/` and nothing else. Every number below can be found in the file named beside it. All of it is analysis and design on paper: nothing was built, powered, measured or tested on hardware. A result of "meets" says that a description falls inside a table computed under stated assumptions. The filings are drafts for the regulator to assess, and the information on rules, licences and export is not guaranteed and must be checked with the authority concerned.

## The mission

A 3U on backbone profile GC-A (PC/104 stack, two-cell battery bus of 6.0 to 8.4 V), sun-synchronous at 450 km, no propulsion, no GNSS receiver, no star tracker, launched as a rideshare free flyer, licensed in Canada. The parts are those of the 3U reference configuration. Computer and radio are open-hardware boards with public pin tables. Power system, magnetorquer board, sun sensors and antenna are commercial parts known here by headline facts only. The camera payload is an allocation to a team, not a design.

## Altitude

The altitude was chosen from the lifetime table of `gencube.analysis` (`out/analysis/altitude_trade.txt`), for a mass with contingency of 3.513 kg and a ballistic coefficient of 40.9 kg/m2. The disposal limit recorded for ISED Decision SMSE-009-26 is five years; the planned mission life is 0.5 years.

| Altitude | Decay time, low solar activity | Mean | High | Low case within 5 years | High case covers 0.5 years |
|---|---|---|---|---|---|
| 400 km | 1.26 a | 0.38 a | 0.20 a | yes | no |
| 450 km (chosen) | 3.99 a | 1.00 a | 0.45 a | yes | no |
| 460 km (interpolated) | 4.95 a | 1.19 a | 0.53 a | yes | yes |
| 475 km (interpolated) | 6.85 a | 1.56 a | 0.67 a | no | yes |
| 500 km | 11.77 a | 2.44 a | 0.98 a | no | yes |
| 550 km | 32.12 a | 5.67 a | 2.04 a | no | yes |

450 km is the highest altitude of the grid at which the decay time in the low activity case stays within the limit, with 1.01 years in hand. The price is mission life: in the high activity case the spacecraft comes down in 0.45 years, short of the 0.5 years planned, and the tool reports that as marginal. At 460 km both tests pass on paper, by 0.05 and 0.03 years. That is too thin to rest on: the value is interpolated, and the atmosphere constants of the model are marked assumed. At 500 km the mission life holds in all three cases and the disposal rule is met only at mean and high activity (11.77 years at low activity).

The decay time grows with the ballistic coefficient, so a heavier build stays up longer. Seven masses of this design are assumed: five parts, the harness allowance and the payload allocation. Run the analysis again when they are weighed.

## What the example shows

Results use five words: meets, marginal, does not meet, unknown (an input is missing), cannot be checked.

| Check | Result | Number behind it | File in `out/` | What a team has to define, upload, measure or decide next |
|---|---|---|---|---|
| Design completeness | unknown | Incomplete: 77 items to define or upload across 10 parts; 0 errors, 14 warnings | `design/…design.en.md` | Upload the vendor data of the power system, magnetorquer board, sun sensors and antenna; read the open repositories for the limits of computer and radio |
| Export flags | meets | No part flagged | `design/…design.en.md` | Check again with the authority whenever a part changes |
| Stack height | meets | Stack 86.8 mm and payload 120.0 mm in 320.5 mm usable; 113.7 mm spare | `design/…design.en.md` | Usable length of the chosen structure (20 mm end allowance is assumed) |
| Stack pins | cannot be checked for two of four boards | Power system and magnetorquer board have no public pin table. Computer and radio get an adapter build: 12 pins connected each, 17 and 18 left open | `design/…design.en.md`, `design/adapters/` | Upload the two pin tables |
| Adapter builds against the blanks | cannot be checked | No error in 1872 and 1835 single-link cases; 4 and 2 supply pins have no recorded voltage, so the builds are reported incomplete | `hw/` | Define the voltage range of the 3.3 V pins of the computer and of the battery pins of the radio |
| Bus addresses, pull-ups, terminators | unknown | No I2C address recorded for computer or radio; 0 pull-up sets known of 1 needed per bus; 0 terminators known of 2 | `design/…design.en.md` | Read them from the board designs and record them |
| Mass | meets, on working masses | 3.011 kg basic, 3.513 kg with contingency, 41.4 % margin to the 6.00 kg of the CubeSat Design Specification. The design report alone says unknown (lower bound 1.225 kg, five parts without a mass) | `documents/mass_budget.en.md` | Weigh or upload the five assumed masses; choose a provider for the real limit |
| Centre of gravity | unknown | Not computed by the documents. The configurator's first estimate, on the lower-bound masses, is 69.4 mm along Z against a limit of 70 mm | `documents/mass_properties_sheet.en.md`, `design/…design.en.md` | Mass properties from the mechanical layout |
| Power: generation against load | does not meet | 3.30 W generated on the least favourable day against 3.47 W of load with contingency (2.90 W without): -5.0 %, where the policy asks for +20 %. The battery heater (4.61 W in eclipse) is not in this average | `documents/power_budget.en.md`, `documents/energy_budget.en.md` | Decide the downlink duty (see the gaps below), or deployable panels; measure the loads, which are all placeholders |
| Eclipse energy | meets | 4.22 Wh drawn, 14.6 % depth of discharge of 28.8 Wh, limit 30 % | `documents/energy_budget.en.md` | Check the capacity against the datasheet (extracted value) |
| Battery bus current | meets | 1.15 A at 6.0 V against 4.0 A | `analysis/check.en.txt` | The pin rating of 2.0 A is assumed |
| Thermal, hot case | meets | Sink 24.5 degC; hottest board 35.1 degC against 85 degC | `analysis/check.en.txt` | Multi-node analysis for the nadir attitude |
| Thermal, cold case, boards | marginal | Sink -41.1 degC against -40 degC for computer, magnetorquer board and radio | `analysis/check.en.txt` | Thermal analysis; real operating ranges of the three boards |
| Thermal, cold case, payload | does not meet | -41.1 degC against -20 degC, 26.1 K short | `analysis/check.en.txt` | Payload heater or a detailed analysis; the payload team sets the real range |
| Thermal class of the sun sensors | unknown | No class recorded | `analysis/check.en.txt` | Define the thermal interface of the sensors |
| Radio links | meets | Margins at 10 degrees elevation: UHF down 6.5 dB, UHF up 24.7 dB, S band down 14.6 dB, against 3 dB | `documents/link_budget.en.md` | Figures of the real radio and antennas; a real station. Radio and station figures are those of the reference classes |
| Data volume | meets | 835.8 Mbit a day of capacity for 525.9 Mbit generated: 59 % against 50 %. Contact 17.4 minutes a day at 45 degrees north | `documents/data_budget.en.md` | Station site; payload data volume |
| Disposal within five years | meets | 3.99 a at low activity, 1.00 a at mean, 0.45 a at high. The regulatory check counts 3.49 a after the end of operations | `analysis/check.en.txt`, `regulatory/en/debris-check.md` | Check the rule against the text of the decision; measured mass |
| Mission life against decay | marginal | 0.45 a at high activity against 0.5 a planned | `analysis/check.en.txt` | Accept the risk, shorten the plan, or fly higher and reopen the disposal case |
| Altitude and size rules | meets | 450 km against the 600 km above which propulsion is required; smallest dimension 10.0 cm, exactly on the limit | `analysis/check.en.txt` | Check both against the decision |
| Debris check as a whole | cannot be checked | 7 of 15 rules cannot be checked (disposal probability, avoidance capability, environment assessment, two collision probabilities, conjunction procedures, situational awareness registration); 2 are met | `regulatory/en/debris-check.md` | Run a debris tool; write the procedures; the organisation profile |
| Radiation screening | meets | 1.40 krad a year; estimate uncertain by a factor of three | `analysis/check.en.txt` | Dose analysis if the orbit or the life changes |
| Stack structure, envelope model | marginal, and analysis needed | Rod margins 1.77 in bending and 48.26 in tension. First lateral mode 150 Hz for the rods alone against a target of 150 Hz, 374 Hz with clamped spacers. Board deflection margin -0.88 from a lower-bound model | `analysis/check.en.txt` | Modal test or a mid-stack tie; board centre support or a test |
| Stack check, mechanical model | unknown on catalogue masses; does not meet without a tie; meets with a tie | Catalogue: 150 g assumed for each of four boards, incomplete. Working masses (554 g): joint margin -0.58. With a tie at 41.1 mm: joint margins 0.99 and 0.27, first mode at least 1021 Hz | `mech/` | Weigh the boards; fix the tie height with the structure vendor |
| Test campaign | unknown levels | No provider chosen: flight-unit vibration falls back on the minimum workmanship spectrum, 6.8 g rms. Qualification envelope 14.5 g rms | `documents/test_campaign.en.md` | Choose the provider; nothing has been tested |
| Launch package | drafts only | 32 deliverables listed: 8 generic, 9 hybrid, 15 mission-specific; 5 of them point to one of the 4 drafts in the package | `documents/launch_package.en.md` | The provider's own schedule and templates |
| Licensing route | the tool recommends a developmental licence | Amateur route excluded by the data given; standard licence possible; ISED decides. The tool states an open point on telemetry and command spectrum | `regulatory/en/route.md` | Ask ISED early |
| Filing timeline | meets | For a launch on 2029-06-15, as of 2026-12-15, every step can still start on time. The first latest start is 2028-06-13 | `regulatory/en/timeline.md` | The launch date is assumed; no launch is booked |
| Filings | unknown | 9 drafts: 71 fields filled, 213 missing, 18 to write by the team, 11 not applicable; 161 paths to complete | `regulatory/en/index.md` | Organisation profile, frequencies, ground station, debris figures. Blanks are left as blanks |
| Frequency search | no frequency chosen | Necessary bandwidth 15.36 kHz (15K4F1D) for telemetry and command, 2000 kHz (2M00G1D) for the S-band downlink. The occupancy records are synthetic | `spectrum/` | Import real occupancy data into the private store; choose bands with ISED |
| Flight software tables | unknown | 6 units generated, all 6 on synthetic stand-in records, so the configuration is reported incomplete. 77 parameters and 34 commands in the XTCE file; 40 limit rows, all empty; 3 hand-written hooks. Generated C++ not compiled, FPP not checked | `fsw/en/report.yaml` | The real unit records; limits and actions; an F Prime build |

Count by result, over the 31 rows: 12 meet (one of them on working masses only), 3 are marginal, 2 do not meet, 10 are unknown or cannot be checked, 1 changes with the run (the mechanical stack check), and 3 are outputs with no pass or fail (launch package, route, frequency search).

## Counts of unknown and assumed values

| What | Count | Where |
|---|---|---|
| Items to define or upload, listed by the configurator | 77, across 10 parts | `design/…design.en.md` |
| Envelope checks answered unknown | 3 (and 1 answered analysis needed), of 44 | `analysis/check.en.txt` |
| Supply pins the hardware builder could not check | 6 | `hw/` |
| Debris rules that cannot be checked | 7 of 15 | `regulatory/en/debris-check.md` |
| Filing fields left blank | 213 missing and 18 to write, of 313 | `regulatory/en/index.md` |
| Units on a stand-in record | 6 of 6 | `fsw/en/report.yaml` |
| Limit rows with no limit and no action | 40 of 40 | `fsw/en/fdir_limits.yaml` |
| Values marked `confidence: assumed`, each with a note | 44: 37 in `mission.yaml` (28 mode powers, 4 duties, 3 payload allocations, altitude, mission life) and 7 in `engineering.yaml` (5 masses, harness allowance, shielding) | the two input files |
| Plain settings marked by an `assumed:` comment | 16 comments: 3 in `mission.yaml`, 10 in `engineering.yaml`, 3 in `regulatory_inputs.yaml` | the three input files |
| Values marked extracted, not yet checked against the vendor document | 3 in `engineering.yaml` (battery capacity, power system mass, panel mass) | `engineering.yaml` |

## Tool defects found and fixed while building the example

Each has a test.

| Defect | Fix |
|---|---|
| `spectrum search --use` printed today's date, so its output changed every day | `--today` sets the date |
| `fsw mission` reported `incomplete: false` and "every unit has a unit record" when every unit was on a stand-in | A stand-in now leaves the configuration incomplete, in `report.yaml`, in the tree's `README.md` and on the command line |
| `fsw mission` read `--lang` from the process arguments, not from its own call, so a call from a program ignored it | The language comes from the arguments of the call |
| `mech check-stack` dropped `--masses` without a word when a mission file was given | The masses are applied in position order and named in the output |
| The configurator planned the coaxial cable of the antenna to the computer | It goes to the radio; with several radios the end is left to assign. The three reference reports were regenerated |
| The generated harness list held 2 of the 5 harnesses of the design report, and the battery description said that no inhibit harness was listed | The documents take the harness plan from the design report |

## Tool gaps recorded, not fixed

1. The configurator does not read the engineering file. Its report keeps mass (lower bound 1.225 kg), thermal classes and centre of gravity as unknown, while the documents made from the same design state 3.011 kg. One design, two states.
2. Nothing compares the mode table with the contact time. The mode table spends 0.10 of each orbit in downlink, 144 minutes a day; the data budget finds 17.4 minutes of contact a day through one station. The power result above rests on the first figure.
3. The power budget leaves the battery heater out of the orbit average. The energy budget says so. The heater draws 4.61 W in eclipse.
4. The link budget takes 437.0 MHz as its UHF placeholder and a station class named for 435 to 438 MHz, an amateur band, while the route recommendation excludes the amateur route.
5. Two packages judge the disposal rules differently. On the probability of disposal the envelope check says meets, because natural decay does not depend on the spacecraft working, and the regulatory check says cannot be checked, because no figure was typed. On the five-year rule the envelope compares the whole decay time (3.99 a) and the regulatory check the time after operations (3.49 a). The regulatory figure matches the analysis only when both `--engineering` and `--design` are given; without the design report it is 3.93 a, because the adapters are missing from the mass.
6. Two structural models look at the stack: 150 Hz (rods alone) or 374 Hz (with spacers) in the envelope check, at least 233 Hz without a tie and at least 1021 Hz with one in the mechanical check. Neither reads the mid-stack tie that the mission file lists as a part: the envelope check still asks for one, and the mechanical check needs its height on the command line. The mechanical check does not read the engineering file.
7. In the mechanical check a span can pass with an equivalent mass above the "table limit" shown beside it (122 g against 114 g here). The closed-form margins decide; the limit shown is that of the next longer span of the table.
8. The regulatory pack does not take mass or inclination from the analysis. Both are listed as missing fields although the mass budget and the orbit table hold them.
9. The flight software generator makes one unit for a part with quantity 2 (the two sun sensors), and writes one language per run. The payload is a unit only when the bindings file names it.
10. The frequency search names the source of a file read with `--use` by its format ("SatNOGS DB"). Only the text of each record and the file name say that the sample is synthetic.

## What was not verified

Nothing here was tested on hardware. The generated C++ was not compiled and the generated FPP was not checked with `fpp-check`. The XTCE file was not validated against the XTCE schema. No vendor document was read for this example: extracted values keep that status. The rules quoted were not checked against the text of the decision or of the procedures.
