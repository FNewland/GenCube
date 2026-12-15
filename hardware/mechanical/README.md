# GenCube mechanical adapters

**Status: open-hardware designs and analyses, unbuilt, unverified, not for flight.** Nothing here has been made, weighed or tested. Licence of the design files: CERN-OHL-P-2.0.

Français : [README.fr.md](README.fr.md)

## What is here

| Path | Content |
|---|---|
| `LOAD_PATH.md` | How loads, bonding and heat travel through the stack cage and its adapters |
| `cad/step/` | STEP files written by CadQuery from the parametric definitions |
| `drawings/` | Dimensioned SVG drawings with a hole table, in English and French |
| `records/` | Catalogue-ready part records (`gencube.part/1`) for stream A to import |
| `UPLOAD_LIST.md` | Vendor dimensions to upload or measure, per structure vendor, panel vendor and example unit |

The parts follow the owner ruling: one stack cage per band (four M3 rods at the PC/104 hole coordinates, one pitch, one orientation), an end adapter per structure vendor, a mid-stack tie per band, a unit tray per unit family, a panel bracket set per panel vendor.

Sizes and mass estimates in aluminium 6061-T6 and 7075-T7351 are in `docs/hardware/mechanical/PARTS_AND_MASS.md`.

## Parametric where vendor data is missing

No structure or panel vendor publishes its hole pattern as coordinates. The end adapter, the tie blocks, the unit trays and the panel bracket therefore carry placeholder patterns, marked as such on each drawing and in each record. `UPLOAD_LIST.md` says what to measure or upload before a pattern can be fixed. Uploaded vendor values go to the private store, outside the repository.

The definitions are in `src/gencube/mech/parts.py`; patterns are in `data/mech/interface_patterns.yaml` and `data/mech/unit_patterns.yaml`.

## Regenerate

```
python -m gencube.mech build        # drawings, records, upload list, tables, STEP files
python -m gencube.mech parts        # sizes and masses
```

STEP export needs CadQuery (`pip install cadquery`). Drawings, records and tables do not.

This information is not guaranteed and must be checked with the authority concerned (export control, launch provider, licence terms of each vendor document).
