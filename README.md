# GenCube

Français : [README.fr.md](README.fr.md)

GenCube is a CubeSat product-line tool for 1U, 2U, 3U, 6U and 12U spacecraft (4U as a custom size). A team picks a size, a payload and catalogue parts; GenCube returns a design that has been analysed, with budgets, interface and harness data, adapter build files, flight software tables, a test campaign, a launch package and pre-filled Canadian filings for the regulator to assess. The aim is independence from any one vendor.

This repository holds Phase 0: the shared core. The catalogue tools, the configurator, the analyses, flight software generation, licensing and hardware are built on it.

## What is here

| Path | Content |
|---|---|
| `src/gencube/core/` | The core package: models, vocabularies, the two data tiers, the stack conflict checker, messages in English and French. Importable on its own; depends on `pydantic`, `pyyaml`, `jsonschema` |
| `src/gencube/cli.py` | The `gencube` command |
| `schemas/` | JSON Schemas of every file type |
| `data/` | Backbone profiles GC-A and GC-B, port classes, payload contracts |
| `catalogue/` | Public part records: open-hardware designs with pin tables, and headline records of commercial parts |
| `examples/` | A 1U and a 3U mission file, a stack with a conflict, a protocol description |
| `tools/` | Seed and documentation tools |
| `docs/` | `CORE_SCHEMA.md` (every model and field), `DATA_TIERS.md` (public and private data, uploads), `CONTRIBUTING.md`, `BUILD_BRIEF.md` |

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
```

Add `--lang fr` for French messages and `--public-only` to ignore the private store.

## Public and private data

The repository is public. Pin tables, command sets and drawings taken from vendor documents are kept in a private store outside it (`GENCUBE_PRIVATE`, default `~/.gencube/private`). Each part record states which of its data groups are complete and which vendor document holds what is missing; a design that rests on missing data is reported as incomplete with the list of what to upload. `docs/DATA_TIERS.md` explains the rules and the checks that enforce them.

## The backbone

Profile `GC-A` (1U to 3U) is a PC/104 stack with a small pass-through core: I2C-A on H1-41/43, a redundant I2C-B on H1-23/21, CAN on H1-1/3, 5 V on H2-25/26, 3.3 V on H2-27/28, ground on H2-29 to 32, and a two-cell battery bus on H2-45/46. Every other pin is open and never passes between boards. Profile `GC-B` (6U and 12U) joins short stacks by a harness or mapping backplane and adds a second CAN bus, a shutdown line and an external debug port. Catalogue boards meet the backbone through one of three adapter blanks (load-board, power-system, computer), each with a build file per board.

## Licences

Code: MIT (`LICENSE`). Hardware: CERN-OHL-P v2. Public data and documents: CC BY 4.0. See `LICENSES.md`.
