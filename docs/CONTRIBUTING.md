# Contributing to GenCube

The lead commits to the repository. Contributors and agents prepare changes in the working tree and do not run `git commit`, `git push` or any other git write unless the lead asks.

## Setting up

```
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
export GENCUBE_PRIVATE=~/.gencube/private     # any directory outside the repository
pytest
```

Python 3.11 or later. `gencube.core` depends on `pydantic`, `pyyaml` and `jsonschema` only and imports nothing else from GenCube; keep it that way, because other projects import the core on its own. Nothing uses the network at run time.

## What may go in the repository

Read `docs/DATA_TIERS.md` first. In short:

- Public: code, schemas, profiles, open-hardware records with their licence, and headline facts about commercial parts (maker, model, category, mass, size, source URL).
- Private, never committed: pin tables, limits, command sets and drawings taken from vendor documents; vendor PDFs and source code; personal data.
- No controlled technical data anywhere, in either tier. A controlled part may have a record with vendor-published values and its export flag.

If you are unsure which tier a value belongs to, put it in the private store and ask.

## Adding or correcting data

- Never invent a pin, a value, a clause or a form number. Leave the value out, or write `null`; unknown is a valid state.
- Give every record a `provenance` with the source document and a confidence. Use `extracted` for anything read by text extraction and not yet checked against the document, and `assumed` for a working assumption.
- Keep the vendor's own signal name in `vendor_name` beside the controlled `function`.
- State completeness honestly: a group is `complete` only when someone has checked it against the source. List what is missing under `needs_upload` with the vendor document that holds it.
- For commercial parts use `gencube data template`, `gencube data import` and `gencube data attach`; they write to the private store.
- For an open-hardware design, add the public record with the design's licence in `licence` and in `provenance.source.licence`.
- Run `gencube validate FILE` on what you wrote.

## Changing the schema

The schemas and their documentation are the contract between the phases of GenCube.

1. Change the model in `src/gencube/core/`. Give every field an English `description`.
2. Add the French description to `docs/fields.fr.yaml`, and prose or an example to `docs/schema_text.yaml` when the change needs explaining.
3. Run `python tools/gen_schema_doc.py` and `gencube schema export`.
4. A change that makes existing files invalid needs a new schema version (`gencube.part/2`) and a note on how to convert.
5. A new vocabulary word goes in `gencube.core.vocab`, in both message catalogues when it is shown to users, and through step 3.

Tests fail when the exported schemas, the generated documents or the French field list are out of date.

## Messages and languages

Every string a user can see comes from `src/gencube/core/i18n/en.yaml` and `fr.yaml` through `t(key, lang, ...)`. Add a key to both files; the parity test fails on a key or a parameter present in one file only. Keys, identifiers, vocabulary words and command-line flags stay English. Documents exist in English and in international French (`NAME.md` and `NAME.fr.md`).

## Writing style

Plain and concrete, in both languages. British and Canadian spelling in English. Say what a thing does and give the number. Do not announce a count of points, do not close with a summary, and keep dashes rare. The build brief lists the words to avoid; a test checks the documents and catalogues for them.

Regulatory content describes; it does not advise. Filings that GenCube generates are drafts for the regulator to assess, and the text says so.

## Tests

```
pytest                    # the whole suite, a few seconds
pytest tests/test_store.py
```

Keep tests fast and free of network access. A change to the tier rules needs a test that tries to break them.

## Licences

Code is MIT. Hardware under `hardware/` is CERN-OHL-P v2. Public data and documents (`data/`, `catalogue/`, `docs/`) are CC BY 4.0. See `LICENSES.md`. By contributing you agree to these licences for your contribution.
