"""Command line of the frequency search: ``python -m gencube.spectrum <command>``."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from gencube.core.errors import GencubeError
from gencube.core.io import to_yaml
from gencube.regulatory.context import load_all
from gencube.regulatory.i18n import notice
from gencube.regulatory.i18n import t as reg_t

from .allocations import load_allocations
from .emission import EmissionError, necessary_bandwidth
from .i18n import LANGS, t
from .importers import IMPORTERS, ImportProblem, load_formats
from .links import fields_filled
from .search import search
from .store import SOURCES, OccupancyStore


def _h(key: str, lang: str) -> str:
    return t(f"cli.help.{key}", lang)


def register(subparsers, lang: str = "en") -> None:
    parser = subparsers.add_parser("spectrum", help=_h("main", lang), description=_h("main", lang))
    _build(parser, lang)
    parser.set_defaults(func=run)


def _build(parser: argparse.ArgumentParser, lang: str) -> None:
    sub = parser.add_subparsers(dest="spec_command", required=True)
    p = sub.add_parser("allocations", help=_h("allocations", lang))
    p.add_argument("--band", help=_h("band", lang))
    p.add_argument("--service", help=_h("service", lang))
    p.add_argument("--route", help=_h("route_filter", lang))
    p.add_argument("--root", help=_h("root", lang))
    p = sub.add_parser("emission", help=_h("emission", lang))
    p.add_argument("modulation", help=_h("modulation", lang))
    p.add_argument("rate", type=float, nargs="?", help=_h("rate", lang))
    p.add_argument("--deviation", type=float, help=_h("deviation", lang))
    p.add_argument("--coding-rate", type=float, help=_h("coding_rate", lang))
    p.add_argument("--max-modulation", type=float, help=_h("max_modulation", lang))
    p.add_argument("-k", type=float, help=_h("k", lang))
    p.add_argument("--root", help=_h("root", lang))
    p = sub.add_parser("import", help=_h("import", lang))
    p.add_argument("source", choices=SOURCES, help=_h("source", lang))
    p.add_argument("file", help=_h("file", lang))
    p.add_argument("--satellites", help=_h("satellites", lang))
    p.add_argument("--layout", choices=("tafl", "header"), help=_h("layout", lang))
    p.add_argument("--column", action="append", default=[], help=_h("column", lang))
    p.add_argument("--private", help=_h("private", lang))
    p.add_argument("--root", help=_h("root", lang))
    p = sub.add_parser("sources", help=_h("sources", lang))
    p.add_argument("--private", help=_h("private", lang))
    p.add_argument("--root", help=_h("root", lang))
    p = sub.add_parser("search", help=_h("search", lang))
    p.add_argument("mission", help=_h("mission", lang))
    p.add_argument("--org", help=_h("org", lang))
    p.add_argument("--inputs", help=_h("inputs", lang))
    p.add_argument("--route", choices=("amateur", "developmental", "standard"), help=_h("route", lang))
    p.add_argument("--variant", choices=("standard", "res32_sdm"), help=_h("variant", lang))
    p.add_argument("--use", action="append", default=[], help=_h("use", lang))
    p.add_argument("--today", help=_h("today", lang))
    p.add_argument("--satellites", help=_h("satellites", lang))
    p.add_argument("--format", choices=("md", "yaml"), default="md", help=_h("format", lang))
    p.add_argument("-o", "--output", help=_h("output", lang))
    p.add_argument("--private", help=_h("private", lang))
    p.add_argument("--root", help=_h("root", lang))
    p = sub.add_parser("fields", help=_h("fields", lang))
    p.add_argument("--root", help=_h("root", lang))


def _columns(pairs: list[str]) -> dict[str, str]:
    out = {}
    for pair in pairs:
        name, sep, header = pair.partition("=")
        if not sep:
            raise ImportProblem("import.error.column")
        out[name.strip()] = header.strip()
    return out


def _read(source: str, path: str, args) -> list:
    return IMPORTERS[source](path, satellites=getattr(args, "satellites", None), layout=getattr(args, "layout", None),
                             columns=_columns(getattr(args, "column", [])), root=args.root)


def run(args, lang: str | None = None) -> int:
    lang = lang or getattr(args, "lang", None) or "en"
    cmd = args.spec_command
    if cmd == "allocations":
        table = load_allocations(args.root)
        print(notice(lang))
        print(t("alloc.region", lang))
        print(table.raw["canada"]["note"][lang])
        head = [t(f"alloc.col.{c}", lang) for c in ("band", "service", "direction", "status", "footnotes", "routes", "confidence", "source")]
        print("| " + " | ".join(head) + " |")
        print("|" + "---|" * len(head))
        for r in table.rows:
            if args.band and r.band.lower() != args.band.lower():
                continue
            if args.service and r.service != args.service:
                continue
            if args.route and args.route not in r.routes:
                continue
            print(f"| {r.low_mhz:g}-{r.high_mhz:g} | {table.service_name(r.service, lang)} | {t('alloc.direction.' + r.direction, lang)} | {t('alloc.status.' + r.status, lang)} | {', '.join(r.footnotes)} | {', '.join(r.routes)} | {t('alloc.confidence.' + r.confidence, lang)} | {r.source} |")
        return 0
    if cmd == "emission":
        result = necessary_bandwidth(args.modulation, args.rate, deviation_hz=args.deviation, coding_rate=args.coding_rate,
                                     max_modulation_hz=args.max_modulation, k=args.k, root=args.root)
        print(t("emission.result", lang, designator=result.designator))
        print(t("emission.bandwidth", lang, hz=f"{result.bandwidth_hz:g}"))
        print(t("emission.formula", lang, formula=result.formula))
        print(t("emission.terms", lang, terms=", ".join(f"{k} = {v:g}" for k, v in result.terms.items())))
        print(t("emission.source", lang, source=result.source + (f" ({result.source_url})" if result.source_url else "")))
        print(t("emission.confidence", lang, confidence=reg_t("confidence." + result.confidence, lang)))
        print(result.note[lang])
        print(t("emission.rounding", lang))
        print(notice(lang))
        return 0
    if cmd == "import":
        records = _read(args.source, args.file, args)
        store = OccupancyStore(args.private, args.root)
        path = store.save(args.source, records, args.file)
        print(t("import.done", lang, count=len(records), file=Path(args.file).name, path=str(path)))
        print(t("import.terms", lang, terms=load_formats(args.root)["sources"][args.source]["licence"]))
        print(t("import.private", lang))
        return 0
    if cmd == "sources":
        for source, info in OccupancyStore(args.private, args.root).info().items():
            name = t(f"search.source.{source}", lang)
            print(t("sources.none", lang, source=name) if info is None else t("sources.some", lang, source=name, count=info["records"], file=info["file"], date=info["imported"]))
        return 0
    if cmd == "search":
        # --today fixes the date shown for files read with --use, so that an output can be reproduced on another day
        today = date.fromisoformat(args.today) if args.today else date.today()
        ctx = load_all(args.mission, args.org, args.inputs, private=args.private, variant=args.variant, today=today, root=args.root)
        if args.use:
            occupancy, info = [], {s: None for s in SOURCES}
            for source, path in _columns(args.use).items():
                records = _read(source, path, args)
                occupancy += records
                info[source] = {"imported": today.isoformat(), "file": Path(path).name, "records": len(records)}
        else:
            store = OccupancyStore(args.private, args.root)
            occupancy, info = store.load(), store.info()
        report = search(ctx, occupancy, route=args.route, store_info=info, root=args.root)
        text = report.to_markdown(lang) if args.format == "md" else to_yaml(report.as_dict(lang))
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
        else:
            sys.stdout.write(text if text.endswith("\n") else text + "\n")
        return 0
    if cmd == "fields":
        print(notice(lang))
        for f in fields_filled(None, lang, args.root):
            print(f"{f['filing']}  {f['field']}  [{t('search.takes.' + f['takes'], lang)}]  {f['label']}")
        return 0
    return 2


def _language(argv: list[str]) -> str:
    for i, arg in enumerate(argv):
        if arg == "--lang" and i + 1 < len(argv) and argv[i + 1] in LANGS:
            return argv[i + 1]
        if arg.startswith("--lang=") and arg[7:] in LANGS:
            return arg[7:]
    return "en"


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    lang = _language(argv)
    parser = argparse.ArgumentParser(prog="gencube.spectrum", description=_h("main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=_h("lang", lang))
    _build(parser, lang)
    args = parser.parse_args(argv)
    try:
        return run(args, args.lang)
    except (EmissionError, ImportProblem) as exc:
        print(t(exc.key, args.lang, **exc.params), file=sys.stderr)
        return 2
    except GencubeError as exc:
        print(exc.message(args.lang), file=sys.stderr)
        return 2
