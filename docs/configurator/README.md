# GenCube configurator: user guide

Version française : [README.fr.md](README.fr.md).

## What it does

The configurator reads one mission file (`gencube.mission/1`) and the catalogue, and writes a design report. It works through nine steps:

1. It resolves each selected part with its option choices, and records which data came from the public catalogue and which from your private store.
2. It proposes a stack order and a slot plan, and checks the stack height against the form factor.
3. It runs the core stack check on the bare boards and proposes one adapter build per board, on one of the three blanks (load-board, power-system, computer).
4. It allocates I2C addresses and CAN node ids, counts pull-up sets and terminators against the profile rules, and proposes option-sheet settings that remove clashes.
5. It plans a harness for each unit outside the stack, by port class.
6. It rolls up mass, a first centre-of-gravity estimate and power by mode, and checks them against the form-factor and dispenser tables and the payload contract.
7. It sums dissipation by thermal class and checks the mix of grounding classes.
8. It flags parts named by the export ruling.
9. It says whether the design is complete, and if it is incomplete, lists per part what to define or upload.

A value the configurator does not have is shown as unknown and added to the list of step 9. It never fills a gap with a guess; where it has to assume something to go on, the assumption is a named parameter and is printed in the report.

## Run it

```
python -m gencube.configurator design examples/configurator/ref-3u-gc-a.yaml -o out/
```

This writes three files into `out/`:

| File | Content |
|---|---|
| `<mission id>.design.yaml` | The machine-readable report, schema `gencube.design/1` (`schemas/gencube.design.1.schema.json`). Every text is held in English and French. |
| `<mission id>.design.en.md` | The report for people, in English. |
| `<mission id>.design.fr.md` | The same report in French. |

Add `--adapters` to write each proposed adapter build as a `gencube.adapter/1` file in `out/adapters/`. The command returns 0 when it found no error, 1 when the design has at least one error, and 2 when a file could not be read.

General options go before the command: `--lang fr` for French messages, `--private DIR` for the private store, `--public-only` to ignore it, `--root DIR` for another data root.

A report made with the private store holds vendor pin data. Its first lines say so. Keep such a report out of the public repository. The reports in `examples/configurator/reports/` were made with `--public-only`.

## Parameters and assumptions

| Option | Default | Meaning |
|---|---|---|
| `--pitch` | the profile value, 15.0 mm (owner ruling of 15 December 2026) | Board pitch of the stack cage, to try another value. |
| `--adapter-height` | the value of the adapter blank design, 13.6 mm (`gencube hw height`) | Height an in-stack adapter adds under its board, to try another value. |
| `--end-allowance` | 20 mm (assumed) | Rail length that is not usable inside the structure, both ends together. |
| `--adapter-mass` | 25 g (assumed) | Mass of one built adapter. |
| `--harness-fraction` | 0.05 (assumed) | Harness and fasteners as a fraction of the listed mass. |
| `--battery-class` | none | For GC-B, whose battery class is not decided: try `2S` (6.0 to 8.4 V) or `4S` (12.0 to 16.8 V). |
| `--dispenser` | all | Check mass and centre of gravity against one dispenser of the form-factor table. |
| `--reorder` | off | Use the rule-based stack order even when the mission gives positions. |

The profile holds three more assumed values that the checks use: 2.0 A per stack pin, and a tolerance of 5 % either way on the 5 V and 3.3 V rails.

## Stack order, slots and height

When every stack part has a `position`, that order is used and the rule-based order is shown beside it. The rule puts the battery and the power system at the reference end, then the computer, attitude units and payload boards, and the radios at the far end.

A board takes one pitch, or more when its record gives component heights that need them. A board without recorded heights is taken as one pitch and its heights go on the list of things to define. A board that needs an adapter is that much taller. The stack length is the distance between the inner faces of the two end adapters, computed by the same function as `gencube mech check-stack`, so the two state one figure for one stack. An adapter build that leaves every supply input of its board open is reported: as an error when the pin table names 5 V, 3.3 V or battery inputs, and as an item to define when the supply pins carry no identified rail. The sum of the stacks and the payload length is compared with the rail length less the end allowance.

On GC-B each stack name in the mission is a short stack. The stacks are placed in columns across the rails (two for a 6U, four for a 12U), and the report adds a plan of the link between stacks: power as a star from the stack with the power system, the data buses as a chain, the debug port to the access port. The profile has not fixed the connector and pins of that link, so the plan is not a build.

## Adapter builds

The stack check is run on the boards as delivered, so its errors describe what would happen in a bare stack. For each board with a pin table the report then gives an adapter build:

- the core pins connected straight through;
- links for a core function that the board has on another pin (for example 3.3 V on H1-45 linked to H2-27);
- every other pin the board uses, left open, with the hazard pins named;
- harness breakouts by port class for the pins that the mission's harness list calls for;
- the checks to make before first power-on.

Three cases are handled on purpose. A pin whose source names the CAN bus and not the line is reported as "needs confirmation" and listed for checking against the vendor document. I2C-B keeps H1-21 and H1-23: a board that uses those pins for something else goes on an adapter that leaves them open. A board that repeats one bus on both pin pairs is connected on the pair of its own bus only, so that the two backbone buses stay separate.

An adapter carries no inhibit function. Switch terminals on stack pins stay open, and the report plans an inhibit harness to the power system.

`python -m gencube.configurator families` finds the boards that can share one build file; see [ADAPTER_FAMILIES.md](ADAPTER_FAMILIES.md).

## Buses

Members of each bus are the stack boards whose connected pins reach it and the units outside the stack that join by harness. For I2C the report lists recorded addresses, clashes, and reserved addresses. For CAN it proposes a node id where none is recorded. Where a part's option sheet has a choice that moves an address or removes a pull-up set, the report proposes that choice. Where no option is recorded it says that the change is a link change or rework to agree with the maker.

The profile asks for one pull-up set per I2C bus and two terminators per CAN bus. The report proposes where they sit: the pull-ups on the computer, the terminators at the two ends of the bus.

## Harness plan

Each unit outside the stack gets one harness entry per port, with its port class (P1 to P10). The class comes from the part record; failing that from the unit's bus type; failing that from a default for the category, and in the last two cases the port goes on the list of things to define. Each entry has a key made of part, variant, revision and port, so that one harness design serves every mission that uses the same unit.

## Budgets, thermal classes and grounding

Mass is the sum of the recorded part masses, the adapters, the payload and the harness allowance. A part without a recorded mass makes the total a lower bound, and the answer against each limit is then "unknown (lower bound X kg)", never "yes"; a lower bound that already exceeds a limit is reported as over. The total is compared with the CubeSat Design Specification limit and with each dispenser.

The centre-of-gravity estimate places each stack board at the middle of its slot, the payload at the +Z end, and anything without a position at the geometric centre. It is a first estimate and it is reported as a warning when it falls outside a limit.

Power by mode comes from the mission's mode table; where the table says nothing for a part, the load of the part record is used. A mode power is for one unit and is multiplied by the quantity of the part, as in `gencube.generate`. A payload power that the table does not state for a mode is unknown, not zero, and makes the totals lower bounds. The battery bus current at its lowest voltage is checked against the pin rating. Generation and battery sizing belong to the power analysis.

Thermal capacities per class are assumed values: 1 W for T0, 4 W for T1, 4 W per 1U face for T2, and the T0 figure for a battery (T3). The T0 and T1 figures rest on a joint conductance that has not been measured for the product-line spacer, and the report says so each time. T4 always asks for a full analysis.

For grounding the report lists the parts by class and flags more than one directly tied board, a directly tied board that is not the power system, and unknown classes.

## Export flags

Parts in the categories named by the export ruling (propulsion, GNSS receivers, star trackers) and parts whose record says a permit is required are flagged. A design with a flagged part is marked as unsuitable for a reference design. The information is not guaranteed and must be checked with the authority concerned; the report carries that notice in both languages.

## Completeness and the upload list

The last section says `complete` or `incomplete`. For an incomplete design it lists, per part, each data group that is partial or missing with the vendor document that holds it, and each single value the configurator looked for and did not find (mass, heights, I2C address, thermal class and so on). Each line starts with "define or upload".

To add data for a commercial part, use the core commands: `gencube data template PART` writes a fill-in file, `gencube data import FILE` stores it in the private store. Then run the configurator again.

## Form-factor tables

`data/form_factors/<size>.yaml` holds, for each size, the limits of the CubeSat Design Specification Rev 14.1 (mass, rail length, centre-of-gravity limits, protrusion, 45 minutes of RF silence, 30 minutes before deployables, switches and inhibits) and one entry per dispenser. Every value carries its source and a confidence word.

```
python -m gencube.configurator form-factor 6U
```

Rail length needs care. The specification gives 366.0 mm for 6U and 12U. Exolaunch calls 340.5 mm the standard length and 365.9 mm "XL". State the length in millimetres when you talk to a provider. 4U is a custom size: its table has no specification limits and takes its numbers from the dispenser.

## Your own board or unit

```
python -m gencube.configurator new-part team.sensor-board --kind board -o team.sensor-board.yaml
python -m gencube.configurator check-part team.sensor-board.yaml
python -m gencube.configurator check-part team.sensor-board.yaml --install
```

`new-part` writes a template record with the fields the configurator needs; `--kind unit` gives the template of a unit outside the stack. `check-part` validates the file, lists what is missing, and for a board says which adapter blank it would take and how many pins would stay open. A board that keeps to the core pins needs no adapter. `--install` stores a valid file in the private store, where the configurator finds it by its id. Put the file in `catalogue/parts/` only if the design is open hardware.

## Reference configurations

`examples/configurator/` holds three missions: `ref-1u-gc-a.yaml`, `ref-3u-gc-a.yaml` and `ref-6u-gc-b.yaml`. Each uses open-hardware boards for the computer and the radio, and commercial headline records for the rest. None uses propulsion, a GNSS receiver or a star tracker. On the public tier each is reported incomplete, with the list of vendor data to upload. The power figures in their mode tables are assumed placeholders.

## Limits

- The link between GC-B stacks is planned and not built, since the profile has not fixed its connector and pins.
- The centre-of-gravity estimate leaves out the structure and panels unless they are listed as parts with a mass.
- Thermal and pin-current figures are assumed values until the adapter blanks and the stack joint are measured.
- Option choices are tried one at a time when the configurator looks for a setting that removes a clash.
- The "merged" count of adapter families holds only when every pin table is complete.
