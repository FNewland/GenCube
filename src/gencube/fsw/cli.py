"""Command line of gencube.fsw: ``python -m gencube.fsw <command>``. The lead wires ``register`` into ``gencube``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from gencube.core import Catalogue, GencubeError
from gencube.core.i18n import LANGS

from .i18n import t


def register(subparsers, lang: str = "en") -> None:
    """Add the ``fsw`` commands to an argparse sub-parser set."""
    h = lambda key: t(f"fsw.cli.{key}", lang)
    p = subparsers.add_parser("validate", help=h("validate"))
    p.add_argument("records", nargs="*", help=h("records"))
    p.add_argument("--strict", action="store_true", help=h("strict"))
    p = subparsers.add_parser("list", help=h("list"))
    p = subparsers.add_parser("classes", help=h("classes"))
    p = subparsers.add_parser("roundtrip", help=h("roundtrip"))
    p.add_argument("records", nargs="*", help=h("records"))
    p = subparsers.add_parser("simulator", help=h("simulator"))
    p.add_argument("record")
    p.add_argument("-o", "--output", required=True, help=h("output"))
    p = subparsers.add_parser("unit", help=h("unit"))
    p.add_argument("record")
    p.add_argument("-o", "--output", required=True, help=h("output"))
    p.add_argument("--fprime-root", help=h("fprime_root"))
    p = subparsers.add_parser("mission", help=h("mission"))
    p.add_argument("mission")
    p.add_argument("-o", "--output", required=True, help=h("output"))
    p.add_argument("--bindings", help=h("bindings"))
    p.add_argument("--fprime-root", help=h("fprime_root"))
    p = subparsers.add_parser("golden", help=h("golden"))
    p.add_argument("-o", "--output", required=True, help=h("output"))
    p.add_argument("--run", action="store_true", help=h("golden_run"))
    p = subparsers.add_parser("import-research", help=h("import_research"))
    p.add_argument("--note", default="/home/claude/research/09_unit_protocols_common_fsw.md", help=h("note"))
    p.add_argument("--dry-run", action="store_true", help=h("dry_run"))


def _language(argv: list[str]) -> str:
    for i, arg in enumerate(argv):
        if arg == "--lang" and i + 1 < len(argv) and argv[i + 1] in LANGS:
            return argv[i + 1]
        if arg.startswith("--lang=") and arg[7:] in LANGS:
            return arg[7:]
    return "en"


def run(args, lang: str = "en", out=None) -> int:
    from . import cpp, fprime, simgen
    from .importer import import_research
    from .mission import generate_mission
    from .model import build_model
    from .records import FswError, ProtocolStore, load_protocol_file
    from .roundtrip import exercise
    from .spec import load_spec
    from .validate import validate_protocol

    out = out or sys.stdout
    say = lambda text="": print(text, file=out)
    cat = Catalogue(root=getattr(args, "root", None), private=getattr(args, "private", None), use_private=not getattr(args, "public_only", False))
    store = ProtocolStore(cat.root, cat.private.root if cat.private else None, use_private=cat.private is not None)
    spec = load_spec(cat.root)

    def load(ref: str):
        return load_protocol_file(ref) if Path(ref).is_file() else store.load(ref)

    def guard(target: str, ids: list[str]) -> None:
        blocked = store.guard_output(target, [i for i in ids if store.has(i)])
        if blocked:
            raise FswError("fsw.error.private_output", records=", ".join(blocked), path=target)

    cmd = args.fsw_command
    if cmd == "list":
        for rid in store.ids():
            p = store.load(rid)
            say(f"{rid:58s} {store.tier(rid):8s} {str(p.unit_class):18s} {str(p.family):18s} {str(p.provenance.confidence or '-')}")
        return 0
    if cmd == "classes":
        for cls in spec.classes.values():
            say(f"{cls.id:18s} {cls.status:9s} {len(cls.operations):2d} {t('fsw.cli.word_operations', lang)}, {len(cls.telemetry):2d} {t('fsw.cli.word_fields', lang)}  {cls.name[lang] if isinstance(cls.name, dict) else cls.name}")
        return 0
    if cmd == "validate":
        bad = 0
        for ref in args.records or store.ids():
            rep = validate_protocol(load(ref), spec, strict=args.strict)
            say(rep.format(lang))
            bad += 0 if rep.ok else 1
        return 1 if bad else 0
    if cmd == "roundtrip":
        failed = 0
        for ref in args.records or store.public_ids():
            p = load(ref)
            try:
                stats = exercise(p)
                say(t("fsw.cli.roundtrip_ok", lang, record=p.id, **stats))
            except AssertionError as exc:
                failed += 1
                say(t("fsw.cli.roundtrip_bad", lang, record=p.id, detail=str(exc)))
        return 1 if failed else 0
    if cmd == "simulator":
        p = load(args.record)
        guard(args.output, [p.id])
        say(str(simgen.write_simulator(p, args.output, store.has(p.id) and store.tier(p.id) == "private")))
        return 0
    if cmd == "unit":
        p = load(args.record)
        guard(args.output, [p.id])
        info = fprime.write_component(build_model(p, spec), args.output, lang=lang)
        say(t("fsw.cli.unit_written", lang, component=info["component"], folder=info["folder"], hooks=len(info["hooks"])))
        if args.fprime_root:
            code, text = fprime.fpp_check([info["folder"] / f"{info['component']}.fpp"], args.fprime_root, cat.root / "fsw" / "GenCube")
            say(t("fsw.cli.fpp_ok" if code == 0 else "fsw.cli.fpp_bad", lang, detail=text))
            return 1 if code else 0
        say(t("fsw.cli.not_compiled", lang))
        return 0
    if cmd == "mission":
        summary = generate_mission(args.mission, args.output, cat, store, args.bindings, lang if getattr(args, "lang_given", "--lang" in sys.argv) else None, args.fprime_root)
        say(t("fsw.cli.mission_written", lang, out=summary["out"], units=summary["units_generated"], missing=len(summary["units_without_record"]), hooks=summary["hand_written_hooks"]))
        for m in summary["units_without_record"]:
            say("  - " + t("fsw.cli.unit_missing", lang, designator=m["designator"], part=m["part"], needs="; ".join(m["needs"]) or m["status"]))
        if summary["stand_ins"]:
            say(t("fsw.cli.stand_ins", lang, count=len(summary["stand_ins"]), units=", ".join(summary["stand_ins"])))
        if summary["fpp_check"] is not None:
            say(t("fsw.cli.fpp_ok" if summary["fpp_check"]["exit_code"] == 0 else "fsw.cli.fpp_bad", lang, detail=summary["fpp_check"]["output"]))
        else:
            say(t("fsw.cli.not_compiled", lang))
        say(t("fsw.legal_notice", lang))
        return 1 if summary["fpp_check"] and summary["fpp_check"]["exit_code"] else 0
    if cmd == "golden":
        guard(args.output, [])
        result = cpp.golden_test([store.load(i) for i in store.public_ids()], args.output)
        say(t("fsw.cli.golden_written", lang, out=result["dir"], requests=result["requests"], replies=result["replies"], transcripts=result["transcripts"], skipped=len(result["skipped"])))
        if args.run:
            code, text = cpp.build_and_run(result, cat.root / "fsw" / "lib" / "gencube_dm")
            say(text.strip())
            return code
        return 0
    if cmd == "import-research":
        result = import_research(args.note, store, args.dry_run)
        for r in result["records"]:
            say(f"{r['id']:62s} {r['items']:3d} {r['kind']:9s} {r['confidence']:11s} {r['licence']}")
        say(t("fsw.cli.import_done", lang, records=result["total_records"], items=result["total_items"], extracted=result["extracted"], second_hand=result["second_hand"],
              missing=len(result["rows_not_found"]) + len(result["rows_without_codes"]), where=str(store.private.root / "protocols") if store.private else "-"))
        say(t("fsw.legal_notice", lang))
        return 0
    return 2


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    lang = _language(argv)
    parser = argparse.ArgumentParser(prog="python -m gencube.fsw", description=t("fsw.cli.main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en")
    parser.add_argument("--root")
    parser.add_argument("--private")
    parser.add_argument("--public-only", action="store_true")
    register(parser.add_subparsers(dest="fsw_command", required=True), lang)
    args = parser.parse_args(argv)
    # an explicit --lang sets the language of the generated tree; without it the mission's own language is used.
    # Read from the arguments of this call, so that main(argv) behaves the same from a program as from the shell.
    args.lang_given = any(a == "--lang" or a.startswith("--lang=") for a in argv)
    try:
        return run(args, lang)
    except GencubeError as exc:
        print(exc.message(lang), file=sys.stderr)
        return 2
