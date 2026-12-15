"""Command line of the envelope analyses: ``python -m gencube.analysis``."""

from __future__ import annotations

import argparse
import sys

import yaml

from . import envelope
from .design import resolve
from .i18n import LANGS, number, t


def register(subparsers, lang: str = "en"):
    """Add the ``analysis`` command to a parent parser (used by the ``gencube`` command line)."""
    parser = subparsers.add_parser("analysis", help=t("cli.help.main", lang))
    _fill(parser, lang)
    parser.set_defaults(func=_run)
    return parser


def _fill(parser, lang: str) -> None:
    sub = parser.add_subparsers(dest="analysis_action", required=True)
    run = sub.add_parser("run", help=t("cli.help.run", lang))
    run.add_argument("--only", action="append", choices=list(envelope.ANALYSES), help=t("cli.help.only", lang))
    run.add_argument("-o", "--output", help=t("cli.help.output", lang))
    lst = sub.add_parser("list", help=t("cli.help.list", lang))
    del lst
    chk = sub.add_parser("check", help=t("cli.help.check", lang))
    chk.add_argument("mission")
    chk.add_argument("-e", "--engineering", help=t("cli.help.engineering", lang))
    chk.add_argument("--design", help=t("cli.help.design", lang))
    chk.add_argument("--yaml", action="store_true", help=t("cli.help.yaml", lang))


def format_check(c, lang: str) -> str:
    label = t(c.key, lang, **c.params) if c.params else t(c.key, lang)
    parts = [f"  [{t('status.' + c.status, lang)}] {label}"]
    if c.value is not None:
        parts.append(f"{number(c.value, 2, lang)} {c.unit}".rstrip())
    if c.limit is not None:
        parts.append(t("cli.limit", lang, limit=number(c.limit, 2, lang), unit=c.unit).rstrip())
    if c.margin is not None:
        parts.append(t("cli.margin", lang, margin=number(c.margin, 2, lang), unit=c.margin_unit).rstrip())
    line = " ; ".join(parts) if lang == "fr" else "; ".join(parts)
    if c.note_key:
        line += "\n      " + t(c.note_key, lang, **c.params)
    return line


def format_results(results: dict, lang: str) -> str:
    lines = [t("cli.statement", lang), ""]
    for analysis_id, res in results.items():
        lines.append(t("cli.result_line", lang, title=t("title." + analysis_id, lang), status=t("status." + res.worst, lang)))
        if not res.inside:
            for o in res.outside:
                lines.append("  " + t("cli.outside", lang, axis=o["axis"], value=o["value"], grid=o["grid"]))
        for c in res.checks:
            lines.append(format_check(c, lang))
        for key, params in res.needed:
            lines.append("  -> " + t(key, lang, **params))
        lines.append("")
    return "\n".join(lines)


def _run(args, out=None) -> int:
    out = out or sys.stdout
    lang = getattr(args, "lang", "en")
    root = getattr(args, "root", None)
    if args.analysis_action == "run":
        for analysis_id, path, seconds in envelope.run(args.only, root, args.output):
            print(t("cli.ran", lang, id=analysis_id, path=str(path), seconds=number(seconds, 1, lang)), file=out)
        return 0
    if args.analysis_action == "list":
        for item in envelope.envelope_summary(root):
            axes = ", ".join(f"{a['name']} ({len(a['values'])})" for a in item["axes"])
            print(f"{item['id']}: {item['title'][lang]}", file=out)
            print("  " + t("cli.axes", lang, axes=axes), file=out)
            print("  " + t("cli.tables", lang, tables=", ".join(item["tables"]), n=item["assumptions"]), file=out)
        return 0
    if args.analysis_action == "check":
        missing = envelope.missing_tables(root)
        if missing:
            print(t("cli.missing_tables", lang, ids=", ".join(missing)), file=sys.stderr)
            return 2
        design = resolve(args.mission, args.engineering, design_report=args.design)
        results = envelope.check(design, root)
        if args.yaml:
            yaml.safe_dump({k: v.as_dict() for k, v in results.items()}, out, sort_keys=False, allow_unicode=True)
        else:
            print(format_results(results, lang), file=out)
        return 1 if any(r.worst == "fail" for r in results.values()) else 0
    return 2


def _language(argv: list[str]) -> str:
    for i, arg in enumerate(argv):
        if arg == "--lang" and i + 1 < len(argv) and argv[i + 1] in LANGS:
            return argv[i + 1]
        if arg.startswith("--lang=") and arg[7:] in LANGS:
            return arg[7:]
    return "en"


def main(argv: list[str] | None = None, out=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    lang = _language(argv)
    parser = argparse.ArgumentParser(prog="python -m gencube.analysis", description=t("cli.help.main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=t("cli.help.lang", lang))
    parser.add_argument("--root", help=t("cli.help.root", lang))
    _fill(parser, lang)
    args = parser.parse_args(argv)
    try:
        return _run(args, out)
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(t("cli.error", lang, message=str(exc)), file=sys.stderr)
        return 2
