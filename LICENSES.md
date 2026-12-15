# Licences

GenCube uses three licences, by kind of content.

| Content | Paths | Licence | SPDX identifier |
|---|---|---|---|
| Code | `src/`, `tools/`, `tests/` | MIT, full text in `LICENSE` | `MIT` |
| Hardware design files | `hardware/` (added in a later phase) | CERN Open Hardware Licence Version 2, Permissive: https://ohwr.org/cern_ohl_p_v2.txt | `CERN-OHL-P-2.0` |
| Public data and documents | `data/`, `catalogue/`, `schemas/`, `examples/`, `docs/`, `README.md`, `README.fr.md` | Creative Commons Attribution 4.0 International: https://creativecommons.org/licenses/by/4.0/legalcode | `CC-BY-4.0` |

The full texts of CERN-OHL-P v2 and CC BY 4.0 are not copied here; add them as `LICENSES/CERN-OHL-P-2.0.txt` and `LICENSES/CC-BY-4.0.txt` before the first release.

## Records of other people's designs

A record in `catalogue/parts/` that describes an open-hardware design states the licence of that design in its `licence` field and in `provenance.source.licence`. The design stays under its own licence. The record is a description of the design (pin names and functions read from its published files), offered under CC BY 4.0. Several of these designs are under share-alike licences (CERN-OHL-S, CERN-OHL-W, CERN OHL v1.2); GenCube copies no design file from them.

Headline records of commercial parts hold facts only: maker, model, category, mass, size and the address of the source document. Product names belong to their owners.

## What is not in the repository

Pin tables, command sets and drawings taken from vendor documents, the documents themselves, vendor source code and personal data are kept in the private store and are not covered by the licences above. See `docs/DATA_TIERS.md`.
