# GenCube engineering: the envelope and the generators

This part of GenCube holds the pre-analysed envelope (`gencube.analysis`) and the document generators (`gencube.generate`). Français : [README.fr.md](README.fr.md).

**The envelope is analysis. The platform is qualified only when a qualification unit has been built and tested.** A table that says "meets" says that a design falls inside what has been analysed, under the assumptions listed with the table. It does not replace the qualification unit, its tests, or the launch provider's review. Rules, licences and export matters quoted in the outputs are not guaranteed and must be checked with the authority concerned.

## Commands

```
python -m gencube.analysis run                      # run every grid, write data/envelope/*.yaml (about 5 s)
python -m gencube.analysis list                     # axes and tables of each envelope
python -m gencube.analysis check MISSION -e ENGINEERING [--design REPORT] [--lang fr] [--yaml]
python -m gencube.generate MISSION -e ENGINEERING [--design REPORT] -o OUT [--languages en|fr|both] [--doc mass_budget]
```

`MISSION` is a `gencube.mission/1` file, or a configurator design report (`gencube.design/1`), which carries the mission it was made from. `--design REPORT` gives the design report beside a mission file. `ENGINEERING` is an optional `gencube.engineering/1` file (see below).

## Inputs

The generators work from a *resolved design* (`gencube.analysis.design.ResolvedDesign`): parts with mass, power by mode, thermal class and position, plus orbit, launch choice and a few settings. `resolve()` builds it from the mission file and the catalogue. Public catalogue records of commercial parts hold headline facts only, so most masses, powers and thermal classes are unknown there. The engineering file supplies them as working values with their confidence:

| Key | Meaning |
|---|---|
| `parts.<designator>` | `mass`, `power_w` by mode, `power_default_w`, `thermal_class`, `operating_c`, `u_faces` |
| `extras` | Items outside the mission's part list: structure, panels, antennas, harness |
| `panel_layout`, `attitude` | `body` or `deployable`; `tumbling`, `nadir` or `sun_pointing` |
| `battery.capacity_wh`, `eclipse_mode` | Pack capacity; the mode assumed in eclipse |
| `radios`, `ground`, `data` | Radio figures that differ from the reference radio; station class, latitude and minimum elevation; data volumes |
| `shielding_mm_al`, `drag.cd`, `stack.load_g`, `launch` | Shielding, drag coefficient, quasi-static load, provider and date when the mission leaves them empty |

A value nobody has supplied stays unknown. An unknown mass leaves the mass budget incomplete; it is never replaced by a guess. A resolved design can be saved and reloaded (`to_dict`, `from_dict`, schema `gencube.resolved_design/1`). The configurator's design report (`gencube.design/1`) is accepted as input: it supplies the stack order, the adapters and their mass, and any mass, mode power or thermal class that the mission, the catalogue and the engineering file leave unknown. It never replaces a known value, and a value it holds as unknown stays unknown. It also supplies the harnesses the configurator planned and the mission file does not list (units outside the stack, the coaxial cable of an antenna, the inhibit lines), so that the harness list and the design report name the same harnesses.

## Confidence

Every number carries one of the core confidence words. Values read from the research notes keep the status the note gave them: a value the note read in a primary document by text extraction is `extracted` until someone checks it against the PDF; arithmetic on such values is `derived`; anything else is `assumed`, with the reasoning beside it in the data file.

## The envelope tables

Each file under `data/envelope/` gives its axes, its tables, its assumptions with their confidence, a short statement of the model and the independent check its tests apply. Inputs are in `data/envelope/inputs/`; change an input and run the grids again. A lookup interpolates linearly between grid points on numeric axes, matches category axes exactly, and never extrapolates: outside the grid it answers with the axis that is out of range and the analysis needed.

| Table | What it means | Main assumptions |
|---|---|---|
| `orbit` | Period, sun-synchronous inclination, beta-angle range, shortest and longest eclipse for circular orbits from 400 to 650 km: sun-synchronous at five local times of ascending node, and the ISS inclination | Circular orbit, J2 node drift, cylindrical shadow. Afternoon nodes are folded onto morning ones; a mission is matched to a tabulated local time within 45 minutes |
| `power` | Orbit-average generation on the least favourable day and as a yearly mean, by size, panel layout and attitude; energy drawn in the longest eclipse; depth of discharge by load and pack capacity | 1.23 W per cell (extracted), two cells per unit of face (assumed), loss factors 0.90 x 0.90 x 0.95 (assumed), no albedo, no shadowing. 2S battery bus 6.0 to 8.4 V for GC-A; the GC-B class is undecided, so its bus current is not checked. In a lookup the loads carry the contingency of the margin policy, and the eclipse load adds the battery heater power of the thermal lookup; a load or heater figure that is missing makes the eclipse result unknown |
| `thermal` | Structure sink temperature, hot and cold, by size, orbit and dissipation, from a one-node model; conductance and power capacity of thermal classes T0 to T2 | Isothermal tumbling body; hot and cold environments from the AFRL guide (extracted); two surface property sets; 15 K model uncertainty and 5 K design margin (extracted). Class figures are those of research note 11, marked assumed. Corner-path conductance 0.0125 to 0.05 W/K by default, 0.26 W/K as the optimistic case |
| `link` | Carrier-to-noise density and margin against elevation for UHF down, UHF up and S-band down, for two ground station classes each | Station classes and path losses are assumed and stated in the inputs; reference radio figures are extracted where the research has them. A mission's own radio figures are applied as differences in dB |
| `lifetime` | Decay time by altitude, ballistic coefficient and solar activity case; model density | Static diffusion atmosphere with constants recalled from the literature (assumed), cross-checked against a textbook table; activity held constant over the decay; drag area one quarter of the body surface |
| `radiation` | Annual total dose by orbit family, altitude and aluminium thickness | An engineering estimate with no transport run behind it, uncertain by about a factor of three. It can clear a design only at its pessimistic end |
| `structure` | Rod bending and tension margins, stack first mode, board first mode, board response and deflection margin | Four M3 rods simply supported at the end adapters; two stiffness models (rods alone, rods with clamped spacers); board as a plate on four corner supports, a lower bound on frequency; proposed qualification envelope of research note 03 as the load. Board pitch read from the profile (15.0 mm); first-mode target of the stack read from `data/mech/loads.yaml` (150 Hz). Adapter blanks in the stack are not in this model |

### Reading a result

| Result | Meaning |
|---|---|
| meets | Inside the grid, and the margin meets the policy with the stated uncertainty applied |
| marginal | Positive but under the policy, or negative only because of the model uncertainty |
| does not meet | Outside the limit even at the favourable end of the model |
| unknown | An input is missing (a mass, a power, a thermal class, a duty) |
| analysis needed | Outside the grid, or a case the envelope cannot settle (thermal class T4, a board deflection from a lower-bound model, an X-band link) |

Points to keep in mind:

- The thermal sink is one node. Fixed attitudes have warm and cold faces that it does not show; the lookup asks for a multi-node analysis for the nadir and sun-pointing attitudes.
- The cold temperature of a part is taken at the sink with no credit for its own heat.
- The board check uses a lower bound on frequency and the full qualification envelope, so it often asks for a centre support or a test. That is its purpose.
- The disposal check applies ISED Decision SMSE-009-26 as recorded in research note 02: de-orbit within five years of end of life, 90 % probability of successful disposal, active propulsion above a 600 km apogee, 10 cm smallest dimension. **The rule text must be checked against the decision itself**; the note records an open wording point. "Meets" requires the low-activity decay time to be within five years; "marginal" means only the mean case is.

## The generated documents

Each document is written as `<name>.en.md`, `<name>.fr.md` and `<name>.yaml` (schema `gencube.generated/1`).

| Document | Content |
|---|---|
| `envelope_check` | The design looked up in every envelope: margins, grid status, analyses still needed |
| `mass_budget` | Items with confidence and contingency; margin against the provider's mass limit, or the CDS typical maximum when no provider is chosen |
| `power_budget` | Power by item and mode, duty-weighted orbit average, generation from the envelope, margin |
| `energy_budget` | Energy per orbit, eclipse energy, depth of discharge, heater power from the thermal envelope |
| `link_budget` | Line items of each link at the minimum elevation; margin against elevation |
| `data_budget` | Data generated per day against downlink capacity through one station, with contact time from a ground-track simulation |
| `electrical_icd` | Backbone pins and rails read from the profile, ports of each unit, vendor data still to upload |
| `harness_list` | Harnesses grouped by port class with the signals of the class |
| `test_campaign` | Platform qualification tests and flight-unit acceptance tests with levels, durations, sources and confidence |
| `launch_package` | Deliverables with due dates relative to launch, each marked generic, hybrid or mission-specific |
| `mass_properties_sheet`, `materials_list`, `battery_inhibit_description`, `hazard_summary` | Drafts of the generic deliverables, filled from the design, with the fields the design does not hold marked to be completed |

### Margin policy

`data/envelope/inputs/margin_policy.yaml`: contingency of 5 % on confirmed values, 10 % on extracted, second-hand and derived values, 20 % on assumed and unknown ones; 20 % system margin on mass and power; depth of discharge at most 30 %; 3 dB link margin; 50 % data margin. These figures are working assumptions for the owner to confirm.

### Test campaign and the fleet route

The baseline is the fleet qualification route: one qualification unit, tested once for the platform and never flown, and acceptance tests on every flight unit. Each test in the campaign states which of the two it belongs to. Qualification levels are the envelope proposed in research note 03 (`data/providers/platform-envelope.yaml`, derived). Flight-unit levels are those of the chosen provider (`data/providers/<provider>.yaml`, with source and confidence). With no provider, or a provider whose guide gives graphs only, the campaign shows the minimum workmanship spectrum as a stated default. No level is set in code.

The tests compute the overall level of every spectrum from its breakpoints and compare it with the level its source states. Two recorded spectra fail that comparison (Arianespace SSMS, Nanoracks soft-stow) and are flagged in their files; the campaign repeats the warning when one of them is used.

## Examples

`examples/engineering/1u`, `3u` and `6u` each hold a mission file, an engineering file and the generated documents in `out/`. They are examples of how the tables read, not flight designs: the 6U leaves its provider and one thermal class open, and carries an X-band link that the envelope does not cover, to show how unknown items and missing analyses appear.

The chain from the configurator runs on the three reference configurations. `examples/configurator/engineering/` holds one engineering file per reference with the few settings a mission file does not hold; masses, thermal classes and the battery capacity are left out there, so the outputs show them as unknown:

```
gencube configurator design examples/configurator/ref-3u-gc-a.yaml -o OUT
gencube analysis check OUT/ref-3u-gc-a.design.yaml -e examples/configurator/engineering/ref-3u-gc-a.engineering.yaml
gencube generate OUT/ref-3u-gc-a.design.yaml -e examples/configurator/engineering/ref-3u-gc-a.engineering.yaml -o OUT/documents
```

## Limits of this version

- ISS deployment is a later variant: provider data for Nanoracks and J-SSOD is present, but safety phases, battery rules and ISS mass limits are not generated.
- Centre of gravity and moments of inertia are not computed; they need the mechanical layout.
- No protoflight campaign is generated.
- Single-event effects, charging and EMC are outside the envelope.
