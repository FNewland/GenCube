"""Command line of the generators: ``python -m gencube.generate``."""

from __future__ import annotations

import argparse
import sys

from gencube.analysis import envelope
from gencube.analysis.i18n import LANGS

from .build import DOCUMENTS, generate
from .render import t


def register(subparsers, lang: str = "en"):
    """Add the ``generate`` command to a parent parser (used by the ``gencube`` command line)."""
    parser = subparsers.add_parser("generate", help=t("cli.help.main", lang))
    _fill(parser, lang)
    parser.set_defaults(func=_run)
    return parser


def _fill(parser, lang: str) -> None:
    parser.add_argument("mission", help=t("cli.help.mission", lang))
    parser.add_argument("-e", "--engineering", help=t("cli.help.engineering", lang))
    parser.add_argument("--design", help=t("cli.help.design", lang))
    parser.add_argument("-o", "--output", default="out", help=t("cli.help.output", lang))
    parser.add_argument("--doc", action="append", choices=DOCUMENTS, help=t("cli.help.doc", lang))
    parser.add_argument("--languages", default="both", choices=["en", "fr", "both"], help=t("cli.help.languages", lang))


def _run(args, out=None) -> int:
    out = out or sys.stdout
    lang = getattr(args, "lang", "en")
    root = getattr(args, "root", None)
    missing = envelope.missing_tables(root)
    if missing:
        print(t("cli.missing_tables", lang, ids=", ".join(missing)), file=sys.stderr)
        return 2
    langs = LANGS if args.languages == "both" else (args.languages,)
    paths = generate(args.mission, args.engineering, args.output, langs, args.doc, root=root, design_report=args.design)
    for path in paths:
        print(t("cli.wrote", lang, path=str(path)), file=out)
    print(t("cli.done", lang, n=len(paths), out=args.output), file=out)
    return 0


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
    parser = argparse.ArgumentParser(prog="python -m gencube.generate", description=t("cli.help.main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=t("cli.help.lang", lang))
    parser.add_argument("--root", help=t("cli.help.root", lang))
    _fill(parser, lang)
    args = parser.parse_args(argv)
    try:
        return _run(args, out)
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(t("cli.error", lang, message=str(exc)), file=sys.stderr)
        return 2
