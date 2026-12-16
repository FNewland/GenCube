# GenCube

Français : [README.fr.md](README.fr.md)

GenCube is a CubeSat product-line tool for 1U, 2U, 3U, 6U and 12U spacecraft (4U as a custom size). A team picks a size, a payload and catalogue parts; GenCube returns a design that has been analysed, with budgets, interface and harness data, adapter build files, flight software tables, a test campaign, a launch package and pre-filled Canadian filings for the regulator to assess. The aim is independence from any one vendor.

This repository holds the shared core and the packages built on it. Every result is analysis or a design on paper. No board, cage or flight software build described here has been made, powered, measured or flown.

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

## Status

| Part | State |
|---|---|
| Envelope tables and budgets | Analysis only. Each table lists its assumptions and their confidence. The platform is qualified only when a qualification unit has been built and tested |
| Stack structural model, mechanical parts | Analysis and parametric design only. Nothing has been machined, assembled or vibrated. Joint stiffness and damping are assumed until measured |
| Bench motherboard and adapter blanks | Board descriptions with netlist checks and unrouted placement files. No schematic, no routed board, nothing built or powered. Two connector body heights in the adapter height budget are estimates |
| Flight software generators | Generated FPP has been checked with `fpp-check`. The generated C++ has not been compiled, and nothing has run on a processor or against a real unit |
| Unit protocol and pin data | Read from documents by text extraction unless a record says otherwise. Check each against the vendor document before use |
| Regulatory outputs | Drafts for the regulator to assess. Rules quoted are not guaranteed and must be checked with the authority concerned |

A check that passes is a statement about a description. A value nobody has supplied is reported as unknown, with what to define or upload.

## Install

```
pip install -e ".[dev]"
```

Python 3.11 or later. Nothing uses the network at run time.

## Use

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

## Public and private data

The repository is public. Pin tables, command sets and drawings taken from vendor documents are kept in a private store outside it (`GENCUBE_PRIVATE`, default `~/.gencube/private`). Each part record states which of its data groups are complete and which vendor document holds what is missing; a design that rests on missing data is reported as incomplete with the list of what to upload. `docs/DATA_TIERS.md` explains the rules and the checks that enforce them.

## The backbone

Profile `GC-A` (1U to 3U) is a PC/104 stack with a small pass-through core: I2C-A on H1-41/43, a redundant I2C-B on H1-23/21, CAN on H1-1/3, 5 V on H2-25/26, 3.3 V on H2-27/28, ground on H2-29 to 32, and a two-cell battery bus on H2-45/46. Every other pin is open and never passes between boards. Profile `GC-B` (6U and 12U) joins short stacks by a harness or mapping backplane and adds a second CAN bus, a shutdown line and an external debug port. Catalogue boards meet the backbone through one of three adapter blanks (load-board, power-system, computer), each with a build file per board.

## Licences

Code: MIT (`LICENSE`). Hardware: CERN-OHL-P v2. Public data and documents: CC BY 4.0. See `LICENSES.md`.
