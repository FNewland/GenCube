# Data tiers and the upload mechanism

GenCube keeps its data in two places. The repository is public. Some of what a design needs comes from vendor documents whose terms have not been checked, and that part stays on the user's machine.

## The two tiers

| Tier | Where | What goes there |
|---|---|---|
| Public | `catalogue/` and `data/` in the repository | Code, schemas, the GC-A and GC-B profiles, port classes, payload contracts; records of open-hardware designs with their pin tables and licence; headline facts about commercial parts (maker, model, category, mass, size, source URL) |
| Private | A directory outside the repository | Pin tables, electrical limits, command sets and drawings taken from vendor documents; the documents themselves; organisation profiles |

The private store is the directory named by the environment variable `GENCUBE_PRIVATE`, or `~/.gencube/private` when the variable is not set. `--private DIR` on the command line overrides both. Its layout:

```
<private store>/
  parts/<id>.yaml          private part data (an overlay on a public record, or a whole record)
  protocols/<id>.yaml      private command sets
  adapters/<id>.yaml       private adapter builds
  documents/<part>/<file>  attached vendor documents
  documents/index.yaml     what was attached, with SHA-256 hashes
```

Vendor PDFs, vendor source code and personal data are never committed. `.gitignore` excludes the usual names, and the rules below do not depend on it.

## How the loader combines the tiers

`gencube.core.Catalogue` reads a record from both tiers and merges them field by field:

- Mappings merge key by key. A pin table is a mapping keyed by pin name, so a private file can add the pin table to a public headline record, or replace a single pin.
- Lists and single values are replaced whole.
- `null` in the private file removes the key.

Every value of the loaded record carries a `tier`: `private` when it came from the private file (or lies inside a part of the record the private file touched), `public` otherwise. Source and confidence are kept as recorded. A record that exists only in the private store is private throughout.

A reference `{ref: ...}` to a private value gives a private value. With the private store switched off (`--public-only`, or `Catalogue(use_private=False)`), the loader sees the public tier only, which is what a fresh clone of the repository sees.

## What stops private data reaching the repository

- The private store refuses to open when its path lies inside the repository, including through a symbolic link.
- Every write of the private store is checked to fall inside the store.
- The public writer (`Catalogue.write_public`) refuses a record that holds any private value, and a record loaded with a private overlay. Copies of such a record are refused too, since each value carries its tier.
- The loader refuses a repository file that marks a value `tier: private`.
- A test (`tests/test_store.py`) runs these paths and then searches the repository tree for the private values.
- Another test checks that no commercial part in `catalogue/parts/` carries a pin table.

## Completeness

Every part record states, for seven data groups, whether the data is `complete`, `partial`, `missing` or `not_applicable`:

| Group | Sections of the record |
|---|---|
| `pins` | `stack`, `connectors`, `ports` |
| `electrical_limits` | `power`, `buses` |
| `grounding` | `grounding` |
| `command_set` | `protocol` |
| `mechanical_drawing` | `mechanical` |
| `thermal_limits` | `thermal` |
| `inhibits` | `inhibits` |

For each group that is not complete, `needs_upload` lists what is missing, the title of the vendor document that holds it, and how the document can be obtained (`vendor_download`, `vendor_request`, `with_purchase`, `nda`, `open_repository`, `measure`, `unknown`).

A pin table read by text extraction is recorded with confidence `extracted` and its group stays `partial`, with the item `verify_pin_table`, until someone has checked it against the document.

A design that uses a part with a group that is partial or missing is reported as incomplete, with the list of what to upload. The core function is `design_completeness(catalogue, part_ids, groups)`. The stack check calls it for the groups `pins`, `electrical_limits` and `grounding`; `gencube validate MISSION` calls it for all groups.

## The four commands

All four take `--lang en` or `--lang fr`.

### `gencube data status [--part ID] [--incomplete]`

Prints, per part, the state of each data group, where the data is held (public catalogue, private store, or no data), what is missing and the vendor document that holds it, and the documents already attached.

```
$ gencube data status --part gomspace.nanopower-p31u
gomspace.nanopower-p31u  (GomSpace NanoPower P31u)
  pin tables: partial [private store]
      - check of the extracted pin table against the document; held in: NanoPower P31u Datasheet; ask the maker for it
  grounding: missing [no data]
      - grounding scheme and mounting-hole tie; held in: NanoPower P31u Datasheet; ask the maker for it
  ...
```

### `gencube data template PART [-o FILE]`

Writes a fill-in YAML for the groups of the part that are partial or missing. The file holds empty sections only, with the shape of each entry shown as comments. An untouched template imports nothing.

### `gencube data import FILE [--source-title T] [--source-rev R] [--source-url U]`

Validates the filled-in file against the schema and stores it in the private store. The file must name the document the values were read from, under `provenance.source` or with `--source-title`; a file without a source is refused. The source and the stated confidence are put on every pin, value and range that names none of its own. An import adds to what the private store already holds for the part. When a group is filled in, set its `status` under `completeness` in the file.

### `gencube data attach PART DOCUMENT [--title T]`

Copies a document into `documents/<part>/` of the private store and records its SHA-256 hash, size and date. The document is not parsed and fills in no value; it is there so that the next person can check the recorded values against it.

## Seeding the private store from research notes

`tools/import_research.py RESEARCH_DIR --matrix PIN_MATRIX.csv --headlines` converts the YAML blocks of the vendor research notes into private part records, with the note's source reference on each record and confidence `extracted` (or `second_hand` where the note says so). With `--headlines` it also writes the public headline record of each part that is a column of the pin matrix. It prints the number of records and pins imported and lists what it could not parse.

`tools/seed_open_hardware.py NOTE_08.md` writes the public records of the open-hardware designs, each with the licence of its design.
