"""Command line of GenCube (Phase 0: data tiers, validation and the stack check)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import (
    Catalogue,
    GencubeError,
    MissionProject,
    StackList,
    check_stack,
    design_completeness,
    export_schemas,
    format_design,
    format_result,
    format_status,
    import_overlay,
    part_status,
    t,
    template_for,
)
from .core.i18n import LANGS


# Sub-packages with a command line of their own. `gencube <name> ...` hands the remaining arguments to that package,
# which is imported only then, so the core commands run without numpy, scipy or the CAD libraries installed.
PACKAGES = ("configurator", "analysis", "generate", "regulatory", "spectrum", "fsw", "hw", "mech", "web")
_GLOBAL_WITH_VALUE = ("--lang", "--root", "--private")


def _package_call(argv: list[str]):
    """Return (package, arguments for it) when the first positional argument names a sub-package, else None."""
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in _GLOBAL_WITH_VALUE:
            i += 2
        elif arg.startswith("-"):
            i += 1
        else:
            return (arg, argv[:i] + argv[i + 1:]) if arg in PACKAGES else None
    return None


def build_parser(lang: str = "en") -> argparse.ArgumentParser:
    def h(key: str) -> str:
        return t(f"cli.help.{key}", lang)

    parser = argparse.ArgumentParser(
        prog="gencube", description=h("main"), epilog="gencube {" + ",".join(PACKAGES) + "} --help",
    )
    parser.add_argument("--lang", choices=LANGS, default="en", help=h("lang"))
    parser.add_argument("--root", help=h("root"))
    parser.add_argument("--private", help=h("private"))
    parser.add_argument("--public-only", action="store_true", help=h("public_only"))
    sub = parser.add_subparsers(dest="command", required=True)

    data = sub.add_parser("data", help=h("data")).add_subparsers(dest="action", required=True)
    status = data.add_parser("status", help=h("status"))
    status.add_argument("--part", action="append", help=h("status_part"))
    status.add_argument("--incomplete", action="store_true", help=h("status_incomplete"))
    template = data.add_parser("template", help=h("template"))
    template.add_argument("part")
    template.add_argument("-o", "--output", help=h("output"))
    imp = data.add_parser("import", help=h("import"))
    imp.add_argument("file")
    imp.add_argument("--source-title", help=h("source_title"))
    imp.add_argument("--source-rev", help=h("source_rev"))
    imp.add_argument("--source-url", help=h("source_url"))
    attach = data.add_parser("attach", help=h("attach"))
    attach.add_argument("part")
    attach.add_argument("document")
    attach.add_argument("--title", help=h("attach_title"))

    check = sub.add_parser("check", help=h("check")).add_subparsers(dest="action", required=True)
    stack = check.add_parser("stack", help=h("stack"))
    stack.add_argument("file")
    stack.add_argument("--all-pins", action="store_true", help=h("all_pins"))

    validate = sub.add_parser("validate", help=h("validate"))
    validate.add_argument("files", nargs="+")

    schema = sub.add_parser("schema", help=h("schema")).add_subparsers(dest="action", required=True)
    export = schema.add_parser("export", help=h("export"))
    export.add_argument("-o", "--output", default=None, help=h("output"))
    return parser


def _language(argv: list[str]) -> str:
    """Read --lang before the parser is built, so that the help text is in that language."""
    for i, arg in enumerate(argv):
        if arg == "--lang" and i + 1 < len(argv) and argv[i + 1] in LANGS:
            return argv[i + 1]
        if arg.startswith("--lang=") and arg[7:] in LANGS:
            return arg[7:]
    return "en"


def _catalogue(args) -> Catalogue:
    return Catalogue(root=args.root, private=args.private, use_private=not args.public_only)


def _run(args, out) -> int:
    lang = args.lang
    if args.command == "schema":
        cat_root = Path(args.root) if args.root else Catalogue(use_private=False).root
        for path in export_schemas(args.output or cat_root / "schemas"):
            print(t("cli.wrote", lang, path=str(path)), file=out)
        return 0

    cat = _catalogue(args)
    if args.command == "data":
        if args.action == "status":
            ids = args.part or cat.ids("part")
            shown = 0
            for part_id in ids:
                status = part_status(cat, part_id)
                if args.incomplete and status.complete:
                    continue
                print(format_status(status, lang), file=out)
                print(file=out)
                shown += 1
            print(t("cli.status_count", lang, shown=shown, total=len(ids)), file=out)
            return 0
        if args.action == "template":
            text = template_for(cat, args.part, lang)
            if args.output:
                Path(args.output).write_text(text, encoding="utf-8")
                print(t("cli.wrote", lang, path=args.output), file=out)
            else:
                print(text, file=out, end="")
            return 0
        if args.action == "import":
            part_id, stored = import_overlay(cat, args.file, args.source_title, args.source_rev, args.source_url)
            print(t("cli.imported", lang, part=part_id, path=str(stored)), file=out)
            print(format_status(part_status(cat, part_id), lang), file=out)
            return 0
        if args.action == "attach":
            if cat.private is None:
                raise GencubeError("error.no_private_store")
            part = cat.part(args.part)
            entry = cat.private.attach(part.id, args.document, args.title)
            print(t("cli.attached", lang, part=part.id, file=entry["file"], sha=entry["sha256"]), file=out)
            return 0

    if args.command == "check" and args.action == "stack":
        doc = cat.load_file(args.file)
        if isinstance(doc, StackList):
            stacks = {"": (doc.profile, [(b.part, b.options) for b in doc.boards])}
        elif isinstance(doc, MissionProject):
            stacks = {name: (doc.profile, [(p.part, p.options) for p in doc.stack_parts(name)]) for name in doc.stacks()}
        else:
            raise GencubeError("error.not_a_stack", path=args.file)
        worst = 0
        for name, (profile, selections) in stacks.items():
            if name:
                print(t("cli.stack_name", lang, name=name), file=out)
            result = check_stack(cat, profile, selections)
            print(format_result(result, lang, all_pins=args.all_pins), file=out)
            print(file=out)
            worst = max(worst, 1 if result.errors else 0)
        return worst

    if args.command == "validate":
        for name in args.files:
            doc = cat.load_file(name)
            print(t("cli.valid", lang, path=name, schema=doc.schema_), file=out)
            if isinstance(doc, MissionProject):
                report = design_completeness(cat, [p.part for p in doc.parts])
                print(format_design(report, lang), file=out)
        return 0
    return 2


def main(argv: list[str] | None = None, out=None) -> int:
    out = out or sys.stdout
    argv = sys.argv[1:] if argv is None else list(argv)
    call = _package_call(argv)
    if call:
        import importlib

        return importlib.import_module(f"gencube.{call[0]}.cli").main(call[1])
    args = build_parser(_language(argv)).parse_args(argv)
    try:
        return _run(args, out)
    except GencubeError as exc:
        print(t("cli.error", args.lang, message=exc.message(args.lang)), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
