# Test campaign

Mission: Engineering example 1U (eng-example-1u), baseline version 0.1, 1U, profile GC-A.

> This document rests on analysis and on values whose confidence is shown beside them. The platform is qualified only when a qualification unit has been built and tested.

Tests of the fleet qualification route with their levels. Each level is taken from the launch provider tables of data/providers with its source and confidence. Check each against the provider's current document and the mission interface control document before the test.

Route: fleet qualification. One qualification unit is built and tested once for the platform and never flies; every flight unit takes acceptance tests.

Launch provider: Exolaunch (EXOpod Nova deployer) (source: EXOpod Nova User Manual, Rev 1.2, June 2024; extracted, not yet checked against the document)

Environment levels are flowed down from: SpaceX Rideshare Payload User's Guide, Version 11, July/August 2026.

## Platform qualification (once, on the qualification unit)

These tests belong to the platform. They are run once on a qualification unit identical to the flight build.

| No. | Test | Belongs to | Level | Duration | Source of the level | Asked for by | Confidence |
|---|---|---|---|---|---|---|---|
| 1 | Functional test before and after each environment | platform qualification | Full functional test, with the mode sequence of a day in the life | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | CDS 3.5.1 | extracted, not yet checked against the document |
| 2 | Natural frequency survey | platform qualification | Low-level sine sweep; first mode to be well above 115 Hz | one sweep per axis | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX 6.7.1; J-SSOD; Arianespace | derived |
| 3 | Random vibration, qualification | platform qualification | 14.5 g rms; breakpoints in g2/Hz: 20 Hz: 0.057, 50 Hz: 0.16, 800 Hz: 0.16, 1350 Hz: 0.056, 2000 Hz: 0.056 | 180 s per axis | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX Table 6-2; GEVS Table 2.2-2; LSP-REQ-317.01B | derived |
| 4 | Sine vibration | platform qualification | 5.0 g, 5 to 125 Hz | 2 octaves per minute | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | Arianespace manuals | derived |
| 5 | Quasi-static load | platform qualification | 21.3 g in any axis, by sine burst or by analysis with a test-verified model | each axis | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX Table 4-1; Arianespace | derived |
| 6 | Shock | platform qualification | Shock response spectrum, Q = 10: 100 Hz: 70.5 g, 2000 Hz: 2100 g, 10000 Hz: 2100 g | 3 hits per axis | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX; Arianespace | derived |
| 7 | Thermal vacuum cycling | platform qualification | -34 to 71 degC | 27 cycles | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX Table 6-2; ECSS-E-ST-10-03C | derived |
| 8 | Inhibit verification | platform qualification | Each inhibit shown to break its circuit; no power and no transmission in the stowed state; timers checked; state of charge as for flight | - | CDS Rev 14.1, 2.3.7 and 2.3.8; SpaceX RPUG v11, 6.7.7 | CDS 2.3.7, 2.3.8; SpaceX 6.7.7 | extracted, not yet checked against the document |
| 9 | Electromagnetic compatibility | platform qualification | Margin of 6 dB by test or 12 dB by analysis | - | SpaceX RPUG v11, Table 6-2 | SpaceX Table 6-2 | extracted, not yet checked against the document |
| 10 | Deployable release tests | platform qualification | Release of each deployable from its restraint; hold time of 30 minutes checked | - | CDS Rev 14.1, 2.2.4 and 2.4.4 | CDS 2.2.4, 2.4.4 | extracted, not yet checked against the document |

The qualification levels are the envelope proposed in research note 03, derived from the provider tables. The envelope is a proposal for the owner to confirm, and it ignores the transmissibility of the dispenser.

The envelope spectrum (14.5 g rms) covers the qualification spectrum of the chosen provider (7.9 g rms) at every breakpoint.

## Acceptance of each flight unit

These tests are run on every flight unit, in this order.

| No. | Test | Belongs to | Level | Duration | Source of the level | Asked for by | Confidence |
|---|---|---|---|---|---|---|---|
| 1 | Functional test, initial | each flight unit | Full functional test, with the mode sequence of a day in the life | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | NASA CubeSat 101; Nanoracks | extracted, not yet checked against the document |
| 2 | Signature sweep before vibration | each flight unit | Low-level sine sweep before and after the random test; frequency shift below 10 %; first mode above 40 Hz | one sweep per axis | SpaceX Rideshare Payload User's Guide v11, 6.7.1 | SpaceX 6.7.1 | extracted, not yet checked against the document |
| 3 | Random vibration, acceptance | each flight unit | 5.57 g rms; breakpoints in g2/Hz: 20 Hz: 0.01, 50 Hz: 0.015, 700 Hz: 0.015, 800 Hz: 0.03, 925 Hz: 0.03, 2000 Hz: 0.00644 | 60 s per axis | SpaceX Rideshare Payload User's Guide, Version 11, July/August 2026, Table 4-6, maximum predicted environment (P95/50), all axes | SpaceX Table 6-2; CDS 3.5.1; Arianespace; Nanoracks; JAXA | extracted, not yet checked against the document |
| 4 | Signature sweep after vibration | each flight unit | Low-level sine sweep before and after the random test; frequency shift below 10 %; first mode above 40 Hz | one sweep per axis | SpaceX Rideshare Payload User's Guide v11, 6.7.1 | SpaceX 6.7.1 | extracted, not yet checked against the document |
| 5 | Inhibit verification | each flight unit | Each inhibit shown to break its circuit; no power and no transmission in the stowed state; timers checked; state of charge as for flight | - | CDS Rev 14.1, 2.3.7 and 2.3.8; SpaceX RPUG v11, 6.7.7 | SpaceX 6.7.7; Nanoracks NR-NRCSD-S0003 | extracted, not yet checked against the document |
| 6 | Functional test after vibration | each flight unit | Full functional test, with the mode sequence of a day in the life | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | NASA CubeSat 101; Nanoracks | extracted, not yet checked against the document |
| 7 | Thermal vacuum bake-out (where the provider asks) | each flight unit | At least 70 degC for at least 3 h in vacuum; fallback 60 degC for 6 h | 3 h dwell, one cycle | NASA LSP-REQ-317.01 Rev B, 30 January 2014 | LSP-REQ-317.01B Table 1; CDS 3.2 | extracted, not yet checked against the document |
| 8 | Battery acceptance (where the provider asks) | each flight unit | Open-circuit voltage, mass, capacity, internal resistance, visual inspection; vibration and vacuum where the provider asks | - | JSC 20793 Rev D, crewed space vehicle battery safety requirements | JSC 20793; NASA CSLI | extracted, not yet checked against the document |
| 9 | Mass, centre of gravity and rail measurement | each flight unit | Mass against the 2.50 kg limit; centre of gravity within 2/2/2 cm of the geometric centre; final mass known to 5 %; rail dimensions on the provider's worksheet | - | EXOpod Nova User Manual Rev 1.2, June 2024 | CDS 2.2.10, 2.2.11; Exolaunch Nova manual; SSMS manual | extracted, not yet checked against the document |
| 10 | Fit check | each flight unit | Virtual fit check with the simplified CAD model, rail measurement on the assembled unit, then a physical fit check in the deployer or a test pod | - | EXOpod Nova User Manual, Rev 1.2, June 2024, Nova manual 2.3.1 | CDS 2.4.7; Exolaunch; Nanoracks | extracted, not yet checked against the document |
| 11 | Functional test, final | each flight unit | Full functional test, with the mode sequence of a day in the life | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | NASA CubeSat 101 | extracted, not yet checked against the document |
| 12 | Penalty vibration (after rework or disassembly) | each flight unit | 5.57 g rms; breakpoints in g2/Hz: 20 Hz: 0.01, 50 Hz: 0.015, 700 Hz: 0.015, 800 Hz: 0.03, 925 Hz: 0.03, 2000 Hz: 0.00644 | 30 s per axis | SpaceX Rideshare Payload User's Guide, Version 11, July/August 2026, Table 4-6, maximum predicted environment (P95/50), all axes | SpaceX; CDS 3.5.2 | extracted, not yet checked against the document |

The provider level is below the minimum workmanship spectrum (6.8 g rms) in part of the band. The envelope of the two gives 7.07 g rms. Whether the platform applies that floor is for the owner to decide; the table shows the provider level.

Provider spectra are defined at the dispenser base. Levels should be derived from testing in the integrated dispenser; where they are not, the report has to state it.

## Configuration control

The fleet route holds only while each flight unit is the same design as the qualification unit. Record against each serial number whether its configuration matches.

A mission-specific payload changes the build. Whether the unit is still the same design as the qualification unit has to be argued with the provider, or shown by a delta qualification.

---

The envelope tables behind this document are analysis. They do not replace the qualification unit, its tests, or the launch provider's own review.

Generated by GenCube (gencube.generate) from the mission file, the engineering file and the catalogue.
