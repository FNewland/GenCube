# GenCube build brief

Owner: Franz Newland. Written 15 December 2026. Every agent working on GenCube reads this first.

## What GenCube is

A CubeSat product-line tool for 1U, 2U, 3U, 6U and 12U spacecraft (4U is a custom size only). A team picks a size, a payload and catalogue parts; GenCube returns a design that has already been analysed, with budgets, interface and harness data, adapter build files, flight software tables, a test campaign, a launch package and pre-filled Canadian filings. Effort goes to custom parts and their interfaces. The goal is independence from any one vendor.

GenCube's core (part records, pin and port model, backbone profile, adapter definitions, classes) is also the common core for C2O (`FNewland/C2O`, a separate teaching platform). Keep the core a small, importable, MIT-licensed Python package with no dependency on the rest of GenCube.

## Owner rulings (binding)

| Item | Ruling |
|---|---|
| Backbone, 1U to 3U (profile `GC-A`) | PC/104 stack. Pass-through core: I2C-A on H1-41 (SDA) and H1-43 (SCL); I2C-B (redundant) on H1-23 (SDA) and H1-21 (SCL); CAN on H1-1 (L) and H1-3 (H); 5 V on H2-25/26; 3.3 V on H2-27/28; ground on H2-29/30/31/32; battery bus on H2-45/46 at 6.0 to 8.4 V (two cells). Every other pin is open by default and never passes between boards. |
| Backbone, 6U and 12U (profile `GC-B`) | Short stacks joined by a harness or mapping backplane carrying the same core signals plus a second CAN bus, a shutdown line and an external debug port. Battery voltage class still to be fixed; keep it a profile parameter. |
| Adapters | A unit-specific adapter per catalogue board is acceptable. Use three blank designs (load-board, power-system, computer), each with a build file per board. Default open; no inhibit function on an adapter; inhibit lines go by harness only. |
| First hardware | Test-bench motherboard and the in-stack adapter blanks, designed in parallel. |
| Mechanical | One stack cage per band (four M3 rods at the PC/104 hole coordinates, one pitch, one orientation); end adapter per structure vendor; mid-stack tie per band; unit tray per unit family; panel bracket set per panel vendor. |
| Flight software | F Prime, with table-driven device managers generated from YAML unit records; PUS-C at the ground boundary; XTCE for the ground database. |
| Missing vendor data | Every part record carries a completeness status per data group. Missing items are listed per part with the vendor document that holds them. Users upload documents or values into a private store outside the repository; a design resting on missing data is marked incomplete with the list of what to upload. |
| Languages | English and French (international French) from the start. Identifiers, keys and CLI flags stay English. |
| Export | Reference designs avoid permit-controlled parts (propulsion, GNSS receivers needing permits, star trackers of 20 arcsec or better). Controlled parts may be in the catalogue, flagged, with vendor-published values only. No controlled technical data anywhere. |
| Regulators, version 1 | Canada (ISED, ITU through ISED, RSSSA, debris decision SMSE-009-26), launch provider package, IARU. |
| Launch baseline | Free-flyer rideshare, fleet qualification route (one qualification unit, acceptance per flight unit). ISS is a later variant. |
| Licences | MIT for code, CERN-OHL-P for hardware, CC BY 4.0 for public data and documents. |

## The repository is public

- Public tier (in the repository): code, schemas, the GC profiles, data from open-hardware designs, and headline facts about commercial parts (name, maker, category, mass, size, source URL).
- Private tier (never in the repository): pin tables, command sets and drawings taken from vendor documents, until each vendor's terms are checked. The private store is a directory outside the repository (default `~/.gencube/private`, override with `GENCUBE_PRIVATE`). In this workspace use `/home/claude/gencube_private`.
- Never commit vendor PDFs, vendor source code, or personal data.

## Research available in this workspace (not in the repository)

`/home/claude/research/01` to `11` (parts, licensing, launch packages, prior art and export, vendor pin-outs, unit interfaces, open backbones, unit protocols, mechanical and adapters, thermal and grounding) and `/home/claude/synth/` (merged pin matrix CSV, `compat.py`). Values there are marked confirmed or unconfirmed; carry that status into every record. Pin tables were read by text extraction and are unverified until checked against the source PDF: record them with confidence `extracted`.

## Rules for every agent

- Work only in the directories you are given. Do not run `git commit`, `git push` or any other git write; the lead commits.
- Python 3.11, standard library plus `pydantic`, `pyyaml`, `jsonschema`, `numpy`, `scipy` where needed. No network at run time. Tests with `pytest`, kept fast; the machine has two cores, so run only your own tests.
- Never invent a pin, value, clause or form number. Unknown is a valid, visible state.
- Every user-facing string goes through the i18n catalogue in English and French.
- Writing style, in both languages: plain and concrete. No "not A but B" frames, no label-colon reveals ("Key point: ..."), no slogans, no announced counts, no summary closers, few em dashes, none of: crucial, vital, pivotal, robust (outside its technical sense), seamless, leverage, landscape, foster, underscore, holistic, nuanced, myriad, paramount, genuinely, truly. British/Canadian spelling.
- Regulatory content is descriptive. State that filings are drafts for the regulator to assess.
- Finish with a short report: what was built, what was tested and how, what is not done, and decisions you made for the owner to confirm.
