"""Command line of the regulatory pack: ``python -m gencube.regulatory <command>``.

``register(subparsers, lang)`` adds the same commands under ``gencube regulatory`` when the
lead wires the package into the main command.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import yaml

from gencube.core.errors import GencubeError
from gencube.core.io import to_yaml
from gencube.core.store import private_root_default

from . import debris as debris_mod
from . import route as route_mod
from . import timeline as timeline_mod
from .context import load_all
from .definitions import load_filings, load_pending, load_timelines
from .i18n import LANGS, notice, t
from .organisation import Organisation, in_repository, load_organisation_file
from .pack import build_pack, write_pack


def _h(key: str, lang: str) -> str:
    return t(f"cli.help.{key}", lang)


def _mission_args(p: argparse.ArgumentParser, lang: str) -> None:
    p.add_argument("mission", help=_h("mission", lang))
    p.add_argument("--org", help=_h("org", lang))
    p.add_argument("--inputs", help=_h("inputs", lang))
    p.add_argument("--variant", choices=("standard", "res32_sdm"), help=_h("variant", lang))
    p.add_argument("--today", help=_h("today", lang))
    p.add_argument("--root", help=_h("root", lang))
    p.add_argument("--private", help=_h("private", lang))
    p.add_argument("--engineering", help=_h("engineering", lang))
    p.add_argument("--design", help=_h("design", lang))


def _report_args(p: argparse.ArgumentParser, lang: str) -> None:
    p.add_argument("--format", choices=("md", "yaml"), default="md", help=_h("format", lang))
    p.add_argument("-o", "--output", help=_h("output", lang))


def register(subparsers, lang: str = "en") -> None:
    """Add the regulatory commands to an argparse sub-parser set."""
    parser = subparsers.add_parser("regulatory", help=_h("main", lang), description=_h("main", lang))
    _build(parser, lang)
    parser.set_defaults(func=run)


def _build(parser: argparse.ArgumentParser, lang: str) -> None:
    sub = parser.add_subparsers(dest="reg_command", required=True)
    p = sub.add_parser("pack", help=_h("pack", lang))
    _mission_args(p, lang)
    p.add_argument("-o", "--output", help=_h("output", lang))
    p.add_argument("--launch-date", help=_h("launch_date", lang))
    p.add_argument("--only-lang", choices=LANGS, help=_h("only_lang", lang))
    for name in ("route", "timeline", "debris"):
        p = sub.add_parser(name, help=_h(name, lang))
        _mission_args(p, lang)
        _report_args(p, lang)
        if name == "timeline":
            p.add_argument("--launch-date", help=_h("launch_date", lang))
    for name in ("filings", "fees", "pending"):
        p = sub.add_parser(name, help=_h(name, lang))
        p.add_argument("--root", help=_h("root", lang))
    p = sub.add_parser("organisation", help=_h("org_cmd", lang))
    p.add_argument("action", choices=("template", "check"), help=_h("org_action", lang))
    p.add_argument("file", nargs="?", help=_h("org_file", lang))


def _context(args):
    today = date.fromisoformat(args.today) if args.today else None
    return load_all(args.mission, args.org, args.inputs, private=args.private, variant=args.variant, today=today, root=args.root,
                    engineering=getattr(args, "engineering", None), design_report=getattr(args, "design", None))


def _emit(args, markdown: str, data: dict) -> None:
    text = markdown if args.format == "md" else to_yaml(data)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text if text.endswith("\n") else text + "\n")


def run(args, lang: str | None = None) -> int:
    lang = lang or getattr(args, "lang", None) or "en"
    cmd = args.reg_command
    if cmd == "pack":
        ctx = _context(args)
        pack = build_pack(ctx, root=args.root, launch_date=args.launch_date)
        out = Path(args.output) if args.output else (Path(args.private).expanduser() if args.private else private_root_default()) / "packs" / ctx.mission["id"]
        if in_repository(out, args.root) and not (ctx.organisation or {}).get("synthetic", True):
            print(t("pack.repo_warning", lang, path=str(out)), file=sys.stderr)
        files = write_pack(pack, out, langs=(args.only_lang,) if args.only_lang else LANGS, root=args.root)
        print(notice(lang))
        print(t("pack.written", lang, count=len(files), path=str(out)))
        if pack.timeline is not None and not pack.timeline.can_be_met:
            print(t("cli.cannot_meet", lang))
        return 0
    if cmd == "route":
        ctx = _context(args)
        rec = route_mod.recommend(ctx, root=args.root)
        _emit(args, rec.to_markdown(lang), rec.as_dict(lang))
        return 0
    if cmd == "timeline":
        ctx = _context(args)
        tl = timeline_mod.build(ctx, args.launch_date, root=args.root)
        if tl is None:
            print(t("timeline.no_date", lang), file=sys.stderr)
            return 2
        _emit(args, tl.to_markdown(lang), tl.as_dict(lang))
        return 0 if tl.can_be_met else 1
    if cmd == "debris":
        ctx = _context(args)
        report = debris_mod.check(ctx, root=args.root)
        _emit(args, report.to_markdown(lang), report.as_dict(lang))
        return 1 if report.state == "fail" else 0
    if cmd == "filings":
        print(notice(lang))
        print(t("cli.filings_header", lang))
        for filing in load_filings(args.root).values():
            print(f"{filing.order:>5}  {filing.id}: {filing.title[lang]}  {len(filing.all_fields())}  {filing.applies.when}")
        return 0
    if cmd == "fees":
        data = load_timelines(args.root)
        print(notice(lang))
        for fee in data["fees"]:
            amount = t("pack.fee_none", lang) if fee["amount"] is None else f"{fee['amount']:,.2f} {fee['currency']}"
            print(f"{fee['filing']}: {amount}; {fee['basis'][lang]} [{t('confidence.' + fee['confidence'], lang)}; {fee.get('fee_year') or fee.get('as_of') or data['recorded']}]")
        for key, d in data["durations"].items():
            print(f"{key}: {d['text'][lang]} [{t('confidence.' + d['confidence'], lang)}; {d['source']}]")
        for key, r in data["rules"].items():
            print(f"{key}: {r['text'][lang]} [{t('confidence.' + r['confidence'], lang)}]")
        return 0
    if cmd == "pending":
        print(notice(lang))
        print(t("pack.pending_intro", lang))
        for item in load_pending(args.root)["items"]:
            print(f"- {item['title'][lang]}: {item['stage'][lang]} {item['effect'][lang]} [{t('confidence.' + item['confidence'], lang)}; {item['url']}]")
        return 0
    if cmd == "organisation":
        if args.action == "template":
            blank = Organisation(id="my-organisation", legal_name="").model_dump(mode="json", by_alias=True)
            sys.stdout.write("# " + notice(lang) + "\n" + yaml.safe_dump(blank, sort_keys=False, allow_unicode=True))
            return 0
        if not args.file:
            print(_h("org_file", lang), file=sys.stderr)
            return 2
        org = load_organisation_file(args.file)
        print(t("cli.org_ok", lang, path=args.file, id=org.id))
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
    parser = argparse.ArgumentParser(prog="gencube.regulatory", description=_h("main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=_h("lang", lang))
    _build(parser, lang)
    args = parser.parse_args(argv)
    try:
        return run(args, args.lang)
    except GencubeError as exc:
        message = exc.message(args.lang)
        print(message, file=sys.stderr)
        return 2
