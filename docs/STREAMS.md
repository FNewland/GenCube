# GenCube build streams: shared rules

Read `docs/BUILD_BRIEF.md` first, then `docs/CORE_SCHEMA.md` and `docs/DATA_TIERS.md`. The core (`src/gencube/core`, `schemas/`, `data/profiles`, `data/port_classes.yaml`) is committed and is the contract. Six streams build on it at the same time in this one working tree, so keep to these rules.

## Ownership

| Stream | Owns (may create and edit) |
|---|---|
| A catalogue and configurator | `src/gencube/core/` (sole editor), `src/gencube/configurator/`, `catalogue/`, `data/form_factors/`, `tools/`, `tests/core*`, `tests/configurator/`, `docs/configurator/` |
| B engineering | `src/gencube/analysis/`, `src/gencube/generate/`, `data/envelope/`, `data/providers/`, `tests/analysis/`, `tests/generate/`, `docs/engineering/` |
| C regulatory | `src/gencube/regulatory/`, `src/gencube/spectrum/`, `data/regulatory/`, `data/spectrum/`, `tests/regulatory/`, `tests/spectrum/`, `docs/regulatory/` |
| D flight software | `src/gencube/fsw/`, `fsw/` (generated-code templates and F Prime side), `data/protocols/`, `tests/fsw/`, `docs/fsw/` |
| E1 electrical hardware | `hardware/electrical/`, `src/gencube/hw/`, `tests/hw/`, `docs/hardware/electrical/` |
| E2 mechanical | `hardware/mechanical/`, `src/gencube/mech/`, `data/mech/`, `tests/mech/`, `docs/hardware/mechanical/` |

Do not edit files outside your paths. In particular do not edit `pyproject.toml`, `src/gencube/cli.py`, `README*`, or `src/gencube/core/` unless you are stream A. If you need a core change, work around it locally, and list the change you want in your report; stream A and the lead will make it.

## Conventions

- **CLI.** Give your package a `cli.py` with `register(subparsers, lang)` and `main(argv)`, runnable as `python -m gencube.<package>`. The lead wires them into `gencube`.
- **Strings.** Keep your English and French strings in `src/gencube/<package>/i18n/en.yaml` and `fr.yaml`, with a parity test. Use the core `t()` if it can load your catalogue; otherwise use a small local wrapper with the same signature and say so in your report.
- **Data files** carry a `schema:` key and provenance (`source`, `confidence`) like core files. Values from the research carry the confidence the research gave them; most pin and level tables are `extracted` until checked against the PDF.
- **Mission input.** Everything you generate comes from a `MissionProject` file plus the catalogue. Use the examples in `examples/` and add your own under `examples/<stream>/`.
- **Extra dependencies** go in your report as a request; import them lazily and skip their tests when absent (`pytest.importorskip`). You may `pip install --break-system-packages` what you need in this workspace.
- **Tests.** Run only your own test folder (`python3 -m pytest tests/<yours> -q`). The machine has two cores and other streams are running; keep any single run under a minute.
- **Settled values (15 December).** CubeSat Design Specification Rev 14.1 rail length: 3U 340.5 mm, 6U and 12U 366.0 mm; Exolaunch calls 340.5 mm the standard 6U/12U and 365.9 mm "XL". JAXA J-SSOD Rev E clause 2.1.5: W6U 10.2 kg at 340.5 mm and 10.8 kg at 366.0 mm; ballistic number at most 115 kg/m². Source note: `/home/claude/research/14_settle_cds_length_jssod_mass.md`.
- **Legal notice.** Every output with legal, licensing or export content carries the notice that the information is not guaranteed and must be checked with the authority concerned, in English and French.
- **No git writes.** The lead commits.

## Report (at most 500 words)

What was built, with the command that runs it; what was tested and the result; what is stubbed or not done; core changes you need; decisions made for the owner to confirm.
