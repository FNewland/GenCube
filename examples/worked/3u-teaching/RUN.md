# Worked example, 3U teaching mission: how to run it

Français : [RUN.fr.md](RUN.fr.md). Results: [FINDINGS.md](FINDINGS.md).

This folder holds one mission taken through the whole GenCube chain: configurator, adapter builds, stack check, envelope analysis, documents, regulatory pack, frequency search and flight software tables. Everything in `out/` was written by the commands below and by nothing else. It is analysis and design on paper. No board, cage or software described here has been built, powered, measured or flown.

## Inputs

| File | What it holds |
|---|---|
| `mission.yaml` | The mission (`gencube.mission/1`): size, orbit, parts from the public catalogue, payload allocation, mode table, radio plan |
| `engineering.yaml` | Working values the public catalogue does not hold (`gencube.engineering/1`): masses, thermal classes, battery capacity, ground station, data volumes |
| `regulatory_inputs.yaml` | What the filings need beyond the mission file (`gencube.regulatory_inputs/1`). No organisation profile is used, so its fields stay blank |
| `fsw_bindings.yaml` | Which unit record each unit uses (`gencube.fsw.bindings/1`). Every record bound here is a synthetic stand-in |
| `altitude_trade.py` | A short script that reads the decay time at several altitudes from the lifetime table of `gencube.analysis` |

Every value marked `confidence: assumed` in the two first files carries a note with the reason. A plain setting that cannot carry a note has a comment that starts with `assumed:`.

## Before you start

Work from the root of the repository, with Python 3.11 or later and the packages of `pyproject.toml` installed. Either install GenCube (`pip install -e .`, then `gencube` replaces `python3 -m gencube.cli` below) or set the path:

```
export PYTHONPATH=src
```

Nothing uses the network. `--public-only` keeps the private store out, so the outputs come from the repository alone. Where a command would print today's date, the date is fixed on the command line (`--today 2026-12-15`), so that the outputs do not change from one day to the next.

## Commands, in order

To check that you reproduce the committed outputs, delete `out/` first (`rm -r examples/worked/3u-teaching/out`), run the block, and compare with `git status` or `git diff`: there should be no change. To keep the committed copy and write elsewhere, set `OUT` to another folder.

```sh
EX=examples/worked/3u-teaching
OUT=$EX/out
mkdir -p $OUT/hw $OUT/mech $OUT/analysis $OUT/spectrum

# 1. Configurator: design report (YAML, English, French) and one adapter build file per board with a pin table
python3 -m gencube.cli --public-only configurator design $EX/mission.yaml -o $OUT/design --adapters

# 2. Hardware builder: each adapter build checked against its blank
python3 -m gencube.cli hw build --public-only $OUT/design/adapters/acubesat.obc-adcs.v2-5.gc-a.yaml > $OUT/hw/acubesat.obc-adcs.v2-5.gc-a.build.en.txt  # exit 2
python3 -m gencube.cli --lang fr hw build --public-only $OUT/design/adapters/acubesat.obc-adcs.v2-5.gc-a.yaml > $OUT/hw/acubesat.obc-adcs.v2-5.gc-a.build.fr.txt  # exit 2
python3 -m gencube.cli hw build --public-only $OUT/design/adapters/libre-space.satnogs-comms.v0-3.gc-a.yaml > $OUT/hw/libre-space.satnogs-comms.v0-3.gc-a.build.en.txt  # exit 2
python3 -m gencube.cli --lang fr hw build --public-only $OUT/design/adapters/libre-space.satnogs-comms.v0-3.gc-a.yaml > $OUT/hw/libre-space.satnogs-comms.v0-3.gc-a.build.fr.txt  # exit 2

# 3. Mechanical stack check: as the catalogue has it, with the working masses of engineering.yaml, then with the tie it proposes
python3 -m gencube.cli mech check-stack $EX/mission.yaml > $OUT/mech/check-stack.1-catalogue-masses.en.txt  # exit 1
python3 -m gencube.cli --lang fr mech check-stack $EX/mission.yaml > $OUT/mech/check-stack.1-catalogue-masses.fr.txt  # exit 1
python3 -m gencube.cli mech check-stack $EX/mission.yaml --masses 184,80,200,90 > $OUT/mech/check-stack.2-working-masses.en.txt  # exit 1
python3 -m gencube.cli --lang fr mech check-stack $EX/mission.yaml --masses 184,80,200,90 > $OUT/mech/check-stack.2-working-masses.fr.txt  # exit 1
python3 -m gencube.cli mech check-stack $EX/mission.yaml --masses 184,80,200,90 --tie 41.1 > $OUT/mech/check-stack.3-with-tie.en.txt
python3 -m gencube.cli --lang fr mech check-stack $EX/mission.yaml --masses 184,80,200,90 --tie 41.1 > $OUT/mech/check-stack.3-with-tie.fr.txt

# 4. Envelope analysis of the design, and the decay time against altitude from the same table
python3 -m gencube.cli analysis check $OUT/design/worked-3u-teaching.design.yaml -e $EX/engineering.yaml > $OUT/analysis/check.en.txt  # exit 1
python3 -m gencube.cli --lang fr analysis check $OUT/design/worked-3u-teaching.design.yaml -e $EX/engineering.yaml > $OUT/analysis/check.fr.txt  # exit 1
python3 $EX/altitude_trade.py $OUT/design/worked-3u-teaching.design.yaml $EX/engineering.yaml > $OUT/analysis/altitude_trade.txt

# 5. The 14 generated documents, in English and French
python3 -m gencube.cli generate $OUT/design/worked-3u-teaching.design.yaml -e $EX/engineering.yaml -o $OUT/documents

# 6. Regulatory pack: route, timeline, debris check and one draft per filing
python3 -m gencube.cli regulatory pack $EX/mission.yaml --inputs $EX/regulatory_inputs.yaml --engineering $EX/engineering.yaml --design $OUT/design/worked-3u-teaching.design.yaml --today 2026-12-15 -o $OUT/regulatory

# 7. Frequency search on SYNTHETIC sample data, and the emission designator of each link
python3 -m gencube.cli spectrum search $EX/mission.yaml --inputs $EX/regulatory_inputs.yaml --use satnogs=data/spectrum/samples/satnogs_transmitters_SYNTHETIC.json --today 2026-12-15 -o $OUT/spectrum/search.SYNTHETIC-sample-data.en.md
python3 -m gencube.cli --lang fr spectrum search $EX/mission.yaml --inputs $EX/regulatory_inputs.yaml --use satnogs=data/spectrum/samples/satnogs_transmitters_SYNTHETIC.json --today 2026-12-15 -o $OUT/spectrum/search.SYNTHETIC-sample-data.fr.md
python3 -m gencube.cli spectrum emission GMSK 9600 > $OUT/spectrum/emission.ttc.en.txt
python3 -m gencube.cli --lang fr spectrum emission GMSK 9600 > $OUT/spectrum/emission.ttc.fr.txt
python3 -m gencube.cli spectrum emission QPSK 1000000 --coding-rate 0.5 > $OUT/spectrum/emission.data-down.en.txt
python3 -m gencube.cli --lang fr spectrum emission QPSK 1000000 --coding-rate 0.5 > $OUT/spectrum/emission.data-down.fr.txt

# 8. Flight software tables, ground database and simulators, with stand-in unit records
python3 -m gencube.cli --public-only fsw mission $EX/mission.yaml --bindings $EX/fsw_bindings.yaml -o $OUT/fsw/en
python3 -m gencube.cli --public-only --lang fr fsw mission $EX/mission.yaml --bindings $EX/fsw_bindings.yaml -o $OUT/fsw/fr
```

Exit status: a line that ends with `# exit 1` or `# exit 2` returns that status, and it is the expected result. `hw build` returns 2 when it finds no error but could not check everything (here, the supply pins have no recorded voltage). `mech check-stack` returns 1 when the stack is outside the envelope or a mass is missing. `analysis check` returns 1 when at least one check does not meet its limit. Every other line returns 0.

## What lands where

| Folder in `out/` | Written by | Content |
|---|---|---|
| `design/` | step 1 | Design report in YAML, English and French; `adapters/` holds one build file per board with a public pin table |
| `hw/` | step 2 | Result of each adapter build check, English and French |
| `mech/` | step 3 | Stack check in three runs, English and French |
| `analysis/` | step 4 | Envelope check, English and French; `altitude_trade.txt` |
| `documents/` | step 5 | The 14 documents, each as `.en.md`, `.fr.md` and `.yaml` |
| `regulatory/` | step 6 | `en/` and `fr/`: route, timeline, debris check, index and nine filing drafts; `values/`: every field with its state |
| `spectrum/` | step 7 | Frequency search on synthetic sample data, and the emission designators |
| `fsw/en/`, `fsw/fr/` | step 8 | Unit list, mode table, limit table skeleton, dictionary, PUS-C mapping, XTCE file, F Prime skeletons, simulators |

Three kinds of content are not real and are labelled where they appear:

- The occupancy records of step 7 come from `data/spectrum/samples/satnogs_transmitters_SYNTHETIC.json`. They are invented. The search output calls its source "SatNOGS DB" because that is the format of the file; the records themselves carry the word SYNTHETIC, and the file names in `out/spectrum/` say so too. Do not use them in a filing.
- Every unit record of step 8 is a synthetic stand-in. `units.yaml` marks each with `stand_in: true`, and `report.yaml` and `README.md` of the tree say that the configuration is incomplete for that reason.
- The filings of step 6 are drafts for the regulator to assess. Fields nobody has supplied are left blank and listed with the path to complete.

## The test

`tests/test_worked_example.py` reads the command block of this file, runs it into a temporary folder and compares every file with `out/`. If you change an input or the tool, run the block again and commit the new `out/`.
