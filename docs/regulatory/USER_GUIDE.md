# Regulatory pack and frequency search: user guide

> Everything these tools write is a draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

Version française : [USER_GUIDE.fr.md](USER_GUIDE.fr.md).

## What the pack is

`gencube.regulatory` reads three files and writes one draft per filing:

| File | Where it lives | What it holds |
|---|---|---|
| Mission file (`gencube.mission/1`) | with the project | orbit, launch, radio plan, ground stations, the `organisation` reference |
| Organisation profile (`gencube.organisation/1`) | private store, `<private>/organisations/<id>.yaml` | legal name, contacts, licensee, control centre, earth station sites, amateur licensee |
| Regulatory inputs (`gencube.regulatory_inputs/1`) | with the project | purpose, orbital elements, radio parameters per link, debris analysis results, sensor, launch details, state of each filing |

The organisation profile is reused across missions and holds personal data, so it stays outside the repository. `examples/regulatory/organisation_example.yaml` shows the layout with invented people. `python -m gencube.regulatory organisation template` prints a blank profile.

The filings of version 1, in the order they are made:

1. Debris mitigation assessment against ISED Decision SMSE-009-26 (an input to filing 3)
2. ITU filing inputs sent by ISED: advance publication, then notification; the Resolution 32 short-duration case is a variant
3. ISED space station spectrum licence application (CPC-2-6-02, issue 7)
4. ISED earth station licence and site approval (CPC-2-6-01), for each Canadian station
5. IARU coordination request, when amateur-satellite bands are used
6. RSSSA operating licence application (Schedule 1 items), when the satellite can sense the Earth's surface
7. Export permit screening inputs, when hardware or technology leaves Canada
8. Licence-evidence letter for the launch provider
9. Space object registration, after launch

The order follows the dependencies. The ISED application carries the debris plan and must lie within six months of the ITU filing. The IARU form quotes the ITU filing. The remote sensing application lists the ISED licence and the ITU registration as supporting documents. The launch provider asks for evidence of all of them two months before launch.

## Commands

```
python -m gencube.regulatory pack MISSION [--org FILE] [--inputs FILE] [-o FOLDER] [--variant res32_sdm]
python -m gencube.regulatory route MISSION [--inputs FILE]
python -m gencube.regulatory timeline MISSION [--inputs FILE] [--launch-date YYYY-MM-DD] [--today YYYY-MM-DD]
python -m gencube.regulatory debris MISSION [--inputs FILE] [--engineering FILE | --design REPORT]
python -m gencube.regulatory filings | fees | pending
python -m gencube.regulatory organisation template | check FILE
```

`--lang fr` before the command gives French messages. A worked example:

```
python -m gencube.regulatory pack examples/regulatory/mission_3u_eo.yaml \
  --org examples/regulatory/organisation_example.yaml \
  --inputs examples/regulatory/inputs_3u_eo.yaml -o /tmp/pack
```

Without `-o` the pack goes to `<private>/packs/<mission id>/`. Without `--org` the profile named by the mission's `organisation` key is read from the private store; when none is found, every field that comes from the profile is listed as missing.

## What `pack` writes

- `en/` and `fr/`: one Markdown document per filing, an index, the route, the timeline and the debris check.
- `values/`: one YAML file per filing with every field: labels in both languages, status, value, the path it came from, source document, clause and confidence.

Each field has one of four states:

| State | Meaning |
|---|---|
| filled | the value was found at the field's path |
| missing | no value; the document names the path to complete, such as `mission.radio_plan[data-down].frequency_mhz` or `inputs.debris.tool` |
| to write | the item has no data path: the team writes, attaches or signs it |
| not applicable | the data show that the field or the whole filing does not apply |

A field marked "may not apply" depends on a condition the data do not decide yet (for example whether a remote sensing licence is needed).

Each field is also marked as platform (generic to a GenCube platform), mission, or organisation, so a team sees what carries over to its next mission.

## What stays for the team to write

The pack fills data. It does not write:

- the statement of conformity with the Radio Regulations, waiver requests and their justification;
- the notarised financial and operational affidavit (signed within 60 days of filing) and every signature;
- the command protection plan and data protection plan of the remote sensing application, the system disposal plan and its guarantee arrangements, the data policy;
- the security forms of the remote sensing contact person, which that person completes;
- link budgets, drawings, coverage maps and other attachments (the pack records a reference to each);
- the ITU database itself: the ITU deliverable is captured in the BR software (SpaceCap, GIMS) and sent through e-Submission by way of ISED; the pack gives the data sheet to type from;
- the IARU form itself (version 40), the launch provider's own letter template, and the export classification of each item.

Disposal reliability and collision probabilities come from the design analysis and are typed into the regulatory inputs. The orbital lifetime is taken from `gencube.analysis` when it can compute one: pass `--engineering FILE` or `--design REPORT` so that it has the masses. A design with a mass still unknown gives no computed lifetime. Without a computed figure, the typed `inputs.debris.orbital_lifetime_years` is used and the output labels it as declared, not computed. The time in orbit after the end of operational life (rule D10) is the orbital lifetime less `mission.orbit.lifetime_years`; a typed `post_mission_lifetime_years` that disagrees with that difference is reported, and the larger figure is used. `debris` compares them with each rule of the decision and reports met, not met, cannot be checked (with the path to complete), or not applicable.

## Route

`route` recommends the amateur-satellite route with IARU coordination, a developmental licence or a standard licence, from `inputs.purpose` and the bands of the radio plan, and lists the reasons for and against each. ISED decides. Its treatment of a university CubeSat is not settled: the published procedure has no small-satellite track, and the 2022 decision says developmental licences are not available for telemetry, tracking and command spectrum. Every answer states this open point. Ask ISED early.

## Timeline

`timeline` works back from the launch date: licence evidence two months before launch, the remote sensing licence 180 days before that, the ISED application 126 days before that, the ITU filing no later than the ISED application. It shows the launch provider's six-month deliverables as a marker. A step whose latest start has passed is flagged, the command exits with status 1, and the assumptions are listed. The IARU states no total time, so that step has no computed start. A service standard is the authority's target, so the dates are planning aids.

## Frequency search

```
python -m gencube.spectrum allocations [--band UHF] [--route amateur]
python -m gencube.spectrum emission GMSK 9600
python -m gencube.spectrum import satnogs|ised|itu|iaru FILE
python -m gencube.spectrum sources
python -m gencube.spectrum search MISSION [--inputs FILE] [--route standard] [--variant res32_sdm] [--use SOURCE=FILE] [--today YYYY-MM-DD]
python -m gencube.spectrum fields
```

The tools use no network. You download the files and import them:

| Source | What to download | Terms |
|---|---|---|
| SatNOGS DB | transmitters and satellites JSON exports | CC BY-SA 4.0 |
| ISED | Spectrum Management System extracts (`TAFL_LTAF_Satellite.zip`, `Site_Data_Extract_ES.zip`, unzipped) | check the licence shown with the download |
| ITU | a Space Explorer export, or BR IFIC tables exported to CSV | not redistributed; kept in the private store |
| IARU | a status page saved from the browser, or a CSV you type | no terms stated; no export exists |

Imported records go to `<private>/spectrum/`. Files under `data/spectrum/samples` are synthetic and serve the tests and the worked example only. `--use SOURCE=FILE` reads a file directly, without the store; `--today YYYY-MM-DD` sets the date shown for such a file, so that an output can be reproduced on another day.

`search` lists, for each link of the radio plan, the allocations that fit the route, the service and the direction; checks the necessary bandwidth against the band; counts the imported records in each band and shows the nearest; names the mission paths to write a choice to and the filing fields that choice fills; and ends with what it cannot see. It makes no interference analysis.

`emission` computes the necessary bandwidth from the modulation and data rate with the formula of Recommendation ITU-R SM.1138-3 and writes it as an emission designator. The FSK formula was read in the Recommendation; the MSK/GMSK result is derived from it; the PSK formula is recorded as assumed until checked. A vendor's measured occupied bandwidth is the better figure when one exists.

## How far the records can be trusted

Each record carries a confidence word. Points to keep in mind:

- Field lists come from research note 02 (15 December 2026), which read the ISED, ITU, IARU and Global Affairs Canada pages. Clause numbers below section level were not recorded for CPC-2-6-02.
- Rows of the allocations table marked "assumed" were written from general knowledge of Article 5 of the Radio Regulations. The Canadian Table of Frequency Allocations (2026) could not be read, so Canadian allocations and footnotes are unknown here.
- The Canadian field list for space object registration is unknown; the fields follow the United Nations model form.
- ITU cost-recovery amounts were read in 2024 slides.
- `python -m gencube.regulatory pending` lists law that is pending (Bill C-28, the Space Act consultation, the S-band framework, the RSSSA regulations review). None of it is applied.
