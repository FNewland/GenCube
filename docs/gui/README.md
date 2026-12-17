# GenCube web interface

Français : [README.fr.md](README.fr.md)

`gencube web` opens the product line in a browser: one mission taken from the configurator to the flight software tables, with the result of every check on one screen. The interface calls the same functions as the command line and adds no analysis of its own. Everything it shows is analysis or a design on paper. Nothing has been built, powered, measured or tested on hardware.

## Start

```
pip install -e ".[web]"
gencube web
```

The command prints the address (`http://127.0.0.1:PORT/`, a free port chosen at start) and serves until Ctrl+C. Without an installed package, run it from the root of the repository as `PYTHONPATH=src python3 -m gencube.cli web`.

| Option | Effect |
|---|---|
| `--public-only` | The private store is not read. Pages hold public data only |
| `--private DIR` | Private store to use (default `GENCUBE_PRIVATE`, else `~/.gencube/private`) |
| `--mission FILE` | Mission opened at start (default: the worked 3U example) |
| `--port N` | Port, when a fixed one is wanted |
| `--workdir DIR` | Work folder for uploaded or created missions and generated flight software trees (default `~/.gencube/web`). It must be outside the repository |
| `--today YYYY-MM-DD` | Date used in the regulatory and spectrum outputs |
| `--open` | Open the page in the default browser |
| `--lang fr` | Language of the messages of the command. The pages have their own switch |
| `--host ADDR --allow-remote` | Serve another address than this computer. See below |

The interface is a single-user tool for one computer and has no login. It binds to `127.0.0.1`, refuses any other address unless `--allow-remote` is given, and answers only requests addressed to this computer. With `--allow-remote`, anyone who can reach the address can read the pages and store data in the private store. It loads nothing from the network: styles, script and drawings come from the package, and the fonts are those of the system.

## Result words

Every result is a word with a symbol; colour only supports it.

| Word | Meaning |
|---|---|
| ✓ meets | Inside the limit, with the margin the policy asks for |
| △ marginal | Inside the limit, with less margin than the policy asks for |
| ✕ does not meet | Outside the limit |
| ? unknown | An input is missing. The page says what to define or upload |
| ⊘ cannot be checked | Data not loaded, a case outside the tables, or a tool that could not run |
| · no verdict | An output with no pass or fail: a list, a draft, a recommendation |
| – not applicable | The check does not apply to the mission |

A missing value is never shown as "meets". A stack checked on assumed board masses is "unknown" even when its margins are positive, and an adapter build with no error but an unchecked supply pin is "cannot be checked".

## Pages

| Page | What it shows | Package functions behind it |
|---|---|---|
| Missions | The worked example, the reference configurations and the other examples; a file opened by path, uploaded, or created from a form (size, orbit, profile, parts). The status strip gives the result of each of the eight stages for the current mission | `core` (mission model and loader) |
| Catalogue | Parts filtered by category, maker, data completeness and export status. A part page lists each data group with its state, the tier that holds it and the "define or upload" list, the export status, and the pin table. With the private store in use, a form stores filled-in values or a vendor document in the private store | `core.part_status`, `template_for`, `import_overlay`, `PrivateStore.attach` |
| Overview | Size, orbit, profile, the status strip, the first open lines of each stage, the files of the mission, the parts | all stages |
| Build | Mission and orbit, the payload needs against the payload contract, and the parts. Choosing a function lists every catalogue part for it, each tried in a copy of the mission: fits, fits with a caution, cannot tell (data missing), cannot be checked, or conflict, with the findings it would add and those it would clear. A part with a conflict can still be selected. Parts are added, replaced, moved in the stack and removed, and their options set. Only missions in the work folder are edited; an example is copied there first | `configurator.configure` on the mission as it is and on each trial |
| Modes and links | The mode table (one column per mode, one row per unit, in watts, with the share of the orbit), the harness, the radio plan and the ground stations, each saved as a whole table. A value that did not change keeps its note; a number typed in is written as assumed | the mission file, checked by `MissionProject` before it is written |
| Backbone and stack | Pin map of headers H1 and H2 with the core pins; per board, the pins that match, are linked, are left open or conflict; the adapter proposal and its blank; the side view of the stack with pitch, adapters, proposed ties, payload and spare length; bus addresses, pull-ups and terminators | `configurator.configure`, `core.check_stack` |
| Adapters | Each adapter build checked against its blank: result, findings, connection plan, the build file and the generated files of the blank (netlist, bill of materials, drawing, board file) | `hw.apply_build`, `hw.export` |
| Mechanical | Per stack: stations, spans, joint and frequency margins, first mode, ties given and proposed. A form runs the check again with working masses and tie heights | `mech.mission.stations_from_mission`, `mech.envelope.check_stack` |
| Analysis | The envelope checks (orbit, power, thermal, links, lifetime and disposal, radiation, structure) with value, limit, margin, confidence and assumptions; the load of each mode against the power generated; decay time against altitude at low, mean and high solar activity with the five-year line | `analysis.resolve`, `analysis.check`, `lifetime.decay_curve` |
| Documents | The 14 generated documents and the design report, read in the browser in English or French, downloaded as Markdown or YAML | `generate.build_all`, `configurator.to_markdown` |
| Regulatory | Licensing route with the reasons, filing timeline, debris checklist rule by rule, filings with filled, missing and to-write counts and every blank field with the path that completes it. Drafts for the regulator to assess | `regulatory.build_context`, `build_pack` |
| Spectrum | Links, necessary bandwidth and emission designator, candidate bands. Occupancy data comes from the private store when something is imported there; otherwise from the synthetic sample of the repository, marked SYNTHETIC on the page | `spectrum.search` |
| Flight software | Units with bus and address, units on stand-in records, mode table, command and telemetry dictionary, the XTCE file and the other generated tables as downloads | `fsw.mission.generate_mission` |
| Findings | Every line of the chain that is not closed, by stage, with the number behind it and what to define next; counts by result; the list as Markdown | all stages |

## Companion files

A mission file is read with up to three files beside it: the engineering file (`engineering.yaml`), the regulatory inputs (`regulatory_inputs.yaml`) and the flight software bindings (`fsw_bindings.yaml`). The interface finds them by the names the examples use, and the overview page takes other paths. A stage without its companion file runs on what the mission file and the catalogue hold, says so, and leaves the missing values unknown.

## The two data tiers

With `--public-only` no private value reaches a page: the catalogue, the checks, the organisation profile and the occupancy data are read from the repository alone. Without it, pages show private values where the store holds them, marked "private". Keep screenshots and saved pages of that mode out of the repository. Values entered on a part page go through `import_overlay` into the private store; nothing in the interface writes to the public catalogue.

## What it does not do

- The build page edits the mission, the orbit, the payload needs and the parts; the "Modes and links" page edits the mode table, the harness, the radio plan and the ground stations. The launch, the regulatory route, the operations concept text and an adapter choice are still edited by hand in the mission file, and the pages follow the file.
- A candidate part is tried in one place only: a stack board on top of the stack, another part outside it. Another position can change the result.
- With public data only, most candidates read "cannot tell" or "cannot be checked", because the public records hold no pin tables. Conflicts between pins, bus addresses and supplies show once those values are in the private store.
- It does not run the envelope grids (`gencube analysis run`), import occupancy data, write an organisation profile, generate CAD or run KiCad checks. Use the command line.
- It does not write the generated documents or the regulatory pack to a folder; it serves them for reading and download.
- It does not compile the generated flight software or check the FPP.
- It does not submit anything to a regulator, and it does not choose a frequency.
- It keeps no history of runs. Each page is computed from the files as they are, and computed again when a file changes.

## Screenshots

`tools/capture_gui.py` starts the interface on the worked 3U example with the public tier only, captures every page at 1440 px (three of them in French as well) into `docs/gui/screenshots/` and writes `manifest.json`. It needs Playwright with a Chromium build.

```
PYTHONPATH=src python3 tools/capture_gui.py
```

## Tests

`tests/web/` renders every page for the worked example and the 6U reference mission in both languages, and checks that an unknown is never shown as a pass, that private values stay out of public-tier pages, and that the command refuses an address other than this computer without `--allow-remote`.
