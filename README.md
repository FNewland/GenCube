# GenCube

Français : [README.fr.md](README.fr.md)

GenCube is a CubeSat product-line tool for 1U, 2U, 3U, 6U and 12U spacecraft (4U as a custom size). A team picks a size, a payload and catalogue parts; GenCube returns a design that has been analysed, with budgets, interface and harness data, adapter build files, flight software tables, a test campaign, a launch package and pre-filled Canadian filings for the regulator to assess. The aim is independence from any one vendor.

**Everything here is analysis or a design on paper.** No board, cage or flight software build described in this repository has been made, powered, measured or flown. A result of "meets" says that a description falls inside a table computed under stated assumptions.

![Overview page of the worked 3U example in the GenCube web interface: eight stages, each with its result and what is still open](docs/img/overview.png)

*The worked 3U example in the web interface, on public data only. Most stages read "cannot be checked" or "unknown" because vendor data has not been supplied. The tool reports that and lists what to upload.*

## What you put in, what you get back

You write one mission file: size, orbit, parts from the catalogue, payload allocation, mode table and radio plan. GenCube takes it through eight stages.

```mermaid
flowchart LR
  M[Mission file] --> C[Configurator]
  C --> H[Adapter builds]
  C --> S[Stack structure]
  C --> A[Envelope analysis]
  A --> D[Documents]
  A --> R[Regulatory drafts]
  R --- P[Frequency search]
  C --> F[Flight software tables]
```

| Stage | What comes out |
|---|---|
| Configurator | Stack order, bus addresses, harness list, mass and power roll-up, and an adapter proposal for each board whose pins differ from the backbone |
| Adapter builds | Each proposal checked against its adapter blank, one single-link fault at a time, with netlist, bill of materials and placement files |
| Stack structure | Rod margins, first mode and board deflection for the stack as configured, and where a mid-stack tie would go |
| Envelope analysis | Orbit, power, thermal, link, lifetime, radiation and structure looked up in pre-computed tables, each line with its margin and the confidence of its inputs |
| Documents | Mass, power and link budgets, electrical ICD, harness list, test campaign and launch package, in English and French |
| Regulatory drafts | Canadian filing drafts with every field the mission file can fill, the debris rule check and the filing timeline. Frequencies are left for the team |
| Frequency search | Necessary bandwidth, emission designator and candidate bands from allocation tables and imported filings |
| Flight software tables | F Prime device manager skeletons, XTCE and PUS-C tables, limit tables and simulator stubs per unit |

Results use five words: meets, marginal, does not meet, unknown (an input is missing) and cannot be checked. A value nobody has supplied is never shown as a pass.

## Try it

```
git clone https://github.com/FNewland/GenCube
cd GenCube
pip install -e ".[web]"
gencube web --public-only --mission examples/worked/3u-teaching/mission.yaml --open
```

Python 3.11 or later. The command opens the worked example in your browser, at a local address that it also prints. The interface runs on your computer only and sends nothing over the network. Guide: [docs/gui/README.md](docs/gui/README.md).

To build your own design, open the "Build" page of a mission: it sets the mission, the orbit, the payload needs and the parts, and tries each catalogue part against the design before you choose it. A part with a conflict can still be chosen and resolved later.

The same chain runs from the command line. [RUN.md](examples/worked/3u-teaching/RUN.md) lists every command, and the outputs they write are committed in `out/` beside it.

## What the worked example shows

One 3U mission at 450 km, taken through the whole chain on public data. The full table is in [FINDINGS.md](examples/worked/3u-teaching/FINDINGS.md).

| Check | Result | Number behind it |
|---|---|---|
| Design completeness | unknown | 77 items to define or upload across 10 parts |
| Mass | meets, on working masses | 3.011 kg, 41.4 % margin to 6.00 kg |
| Power, generation against load | does not meet | 3.30 W generated against 3.47 W with contingency |
| Thermal, cold case | marginal for three boards, does not meet for the payload | Sink at -41.1 degC |
| Radio links | meets | Smallest margin 6.5 dB against 3 dB |
| Disposal within five years | meets | 3.99 a at low solar activity |
| Adapter builds | cannot be checked | No error found, but six supply pins have no recorded voltage |
| Filings | unknown | 9 drafts; 213 of 313 fields still blank |
| Flight software tables | unknown | All 6 units on synthetic stand-in records |

![Power section of the analysis page: load of each mode against the power generated](docs/img/analysis-power.png)

The example is left with its failures in place. They show what the tool reports when a design does not close, and what a team would have to define, upload, measure or decide next.

## Independence from a vendor

The catalogue holds 94 public part records in 23 categories, from commercial makers and open-hardware projects. Boards meet a small common backbone through one of three adapter blanks, so a board from another maker needs a new build file and not a new spacecraft design.

![Pin map of backbone profile GC-A: the core pins are filled and named](docs/img/backbone-pins.png)

Profile `GC-A` (1U to 3U) is a PC/104 stack with a small pass-through core: I2C-A on H1-41/43, a redundant I2C-B on H1-23/21, CAN on H1-1/3, 5 V on H2-25/26, 3.3 V on H2-27/28, ground on H2-29 to 32, and a two-cell battery bus on H2-45/46. Every other pin is open and never passes between boards. Profile `GC-B` (6U and 12U) joins short stacks by a harness or mapping backplane and adds a second CAN bus, a shutdown line and an external debug port. Catalogue boards meet the backbone through one of three adapter blanks (load-board, power-system, computer), each with a build file per board.


![Side view of the worked 3U stack, drawn to scale: boards, adapters, payload and spare length](docs/img/stack-side.png)

## Public and private data

The repository is public. Pin tables, command sets and drawings taken from vendor documents are kept in a private store outside it (`GENCUBE_PRIVATE`, default `~/.gencube/private`). Each part record states which of its data groups are complete and which vendor document holds what is missing; a design that rests on missing data is reported as incomplete with the list of what to upload. `docs/DATA_TIERS.md` explains the rules and the checks that enforce them.

## How far along it is

| Part | State |
|---|---|
| Envelope tables and budgets | Analysis only. Each table lists its assumptions and their confidence. The platform is qualified only when a qualification unit has been built and tested |
| Stack structural model, mechanical parts | Analysis and parametric design only. Nothing has been machined, assembled or vibrated. Joint stiffness and damping are assumed until measured |
| Bench motherboard and adapter blanks | Board descriptions with netlist checks and unrouted placement files. No schematic, no routed board, nothing built or powered. Two connector body heights in the adapter height budget are estimates |
| Flight software generators | Generated FPP has been checked with `fpp-check`. The generated C++ has not been compiled, and nothing has run on a processor or against a real unit |
| Unit protocol and pin data | Read from documents by text extraction unless a record says otherwise. Check each against the vendor document before use |
| Regulatory outputs | Drafts for the regulator to assess. Rules quoted are not guaranteed and must be checked with the authority concerned |

A check that passes is a statement about a description. A value nobody has supplied is reported as unknown, with what to define or upload.

## Command line

```
pip install -e ".[dev]"
```

```
gencube validate examples/mission_1u.yaml          # check a mission file and list missing data
gencube check stack examples/stack_conflict.yaml   # pin, bus and grounding check, with adapter proposals
gencube data status --incomplete                   # what is missing per part, and which document holds it
gencube data template PART -o part.yaml            # fill-in file for the missing data of a part
gencube data import part.yaml                      # store the filled-in file in the private store
gencube data attach PART document.pdf              # keep a vendor document in the private store
gencube schema export                              # rewrite schemas/

gencube configurator design MISSION -o OUT --adapters    # design report and adapter build files
gencube analysis check OUT/ID.design.yaml -e ENGINEERING # look the design up in the envelope tables
gencube generate OUT/ID.design.yaml -e ENGINEERING -o DOCS   # budgets, ICD, test campaign, launch package
gencube regulatory debris MISSION --inputs INPUTS  # debris rule check; pack writes the filing drafts
gencube fsw mission MISSION --bindings BINDINGS -o OUT   # flight software tables and skeletons
gencube hw check                                   # netlist checks of the board descriptions
gencube hw build BUILD.yaml                        # check an adapter build file against its blank
gencube mech check-stack MISSION                   # stack structural check
gencube web                                        # the same chain in a browser, on this computer only (pip install -e ".[web]")
```

Add `--lang fr` for French messages and `--public-only` to ignore the private store. Each package has its own guide under `docs/`.

## What is here

| Path | Content |
|---|---|
| `src/gencube/core/` | The core package: models, vocabularies, the two data tiers, the stack conflict checker, messages in English and French. Importable on its own; depends on `pydantic`, `pyyaml`, `jsonschema` |
| `src/gencube/configurator/` | From a mission file: stack order, adapter builds, bus addresses, harness list, mass and power roll-up, design report (`gencube.design/1`) |
| `src/gencube/analysis/` | Pre-computed envelope tables (orbit, power, thermal, link, lifetime, radiation, structure) and the lookup of a design in them |
| `src/gencube/generate/` | Budgets, electrical ICD, harness list, test campaign and launch package documents, in English and French |
| `src/gencube/regulatory/`, `src/gencube/spectrum/` | Canadian filing drafts, the debris rule check, frequency allocations and emission designators |
| `src/gencube/fsw/` | Unit protocol records and generators for F Prime device managers, XTCE and PUS-C tables, simulator stubs |
| `src/gencube/hw/`, `hardware/electrical/` | Bench motherboard and three adapter blanks as board descriptions, netlist checks, build-file checks, generated netlists and placement files |
| `src/gencube/mech/`, `hardware/mechanical/` | Stack cage, end adapter, mid-stack tie and unit tray as parametric parts, with the stack structural model |
| `src/gencube/web/` | Local web interface over every package (`gencube web`), in English and French; guide in `docs/gui/README.md` |
| `src/gencube/cli.py` | The `gencube` command; each package is a sub-command |
| `schemas/` | JSON Schemas of every file type |
| `data/` | Backbone profiles GC-A and GC-B, port classes, payload contracts, envelope tables, provider levels, regulatory and mechanical data |
| `catalogue/` | Public part records: open-hardware designs with pin tables, GenCube mechanical parts, and headline records of commercial parts |
| `examples/` | Mission files, the three reference configurations with their reports, and examples per package. `examples/worked/3u-teaching/` takes one mission through the whole chain, with the commands (`RUN.md`) and what the results show (`FINDINGS.md`) |
| `tools/` | Seed and documentation tools |
| `docs/` | `CORE_SCHEMA.md`, `DATA_TIERS.md`, `CONTRIBUTING.md`, `BUILD_BRIEF.md`, and one folder per package |

## Licences

Code: MIT (`LICENSE`). Hardware: CERN-OHL-P v2. Public data and documents: CC BY 4.0. See `LICENSES.md`.
