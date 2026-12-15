"""Command line of ``gencube.hw``: ``python -m gencube.hw``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml
from pydantic import ValidationError

from .build import BuildResult, apply_build, board_for, format_plan, load_build, load_part_file
from .check import CheckResult, check_board
from .i18n import LANGS, t
from .model import Board, board_ids, load_board, repo_root


def _add_commands(sub, lang: str) -> None:
    sub.add_parser("boards", help=t("hw.cli.boards", lang))
    chk = sub.add_parser("check", help=t("hw.cli.check", lang))
    chk.add_argument("board", nargs="*", help=t("hw.cli.board", lang))
    chk.add_argument("--profile", help=t("hw.cli.profile", lang))
    chk.add_argument("--details", action="store_true", help=t("hw.cli.details", lang))
    bld = sub.add_parser("build", help=t("hw.cli.build", lang))
    bld.add_argument("build_file", help=t("hw.cli.build_file", lang))
    bld.add_argument("--part", help=t("hw.cli.part_file", lang))
    bld.add_argument("--private", help=t("hw.cli.private", lang))
    bld.add_argument("--public-only", action="store_true", help=t("hw.cli.public_only", lang))
    gen = sub.add_parser("generate", help=t("hw.cli.generate", lang))
    gen.add_argument("-o", "--output", help=t("hw.cli.output", lang))
    hgt = sub.add_parser("height", help=t("hw.cli.height", lang))
    hgt.add_argument("board", help=t("hw.cli.board", lang))
    kic = sub.add_parser("kicad-check", help=t("hw.cli.kicad", lang))
    kic.add_argument("-o", "--output", help=t("hw.cli.output", lang))


def register(subparsers, lang: str = "en"):
    """Add the ``hw`` command to the main ``gencube`` command line."""
    parser = subparsers.add_parser("hw", help=t("hw.cli.main", lang))
    _add_commands(parser.add_subparsers(dest="hw_command", required=True), lang)
    parser.set_defaults(func=run)
    return parser


def build_parser(lang: str = "en") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m gencube.hw", description=t("hw.cli.main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=t("hw.cli.lang", lang))
    _add_commands(parser.add_subparsers(dest="hw_command", required=True), lang)
    return parser


def format_checks(board: Board, results: list[CheckResult], lang: str = "en", details: bool = False) -> str:
    lines = [t("hw.report.board", lang, id=board.id, title=board.title.get(lang, "")) + " " + t("hw.report.against", lang, profile=board.profile.id),
             "  " + t("hw.status_line", lang)]
    for r in results:
        if r.status == "not_applicable":
            continue
        params = {k: _show(v, lang) for k, v in r.params.items() if k not in ("rows", "distances")}
        try:
            text = t(f"hw.check.{r.code}" + ("_open" if r.status == "open" else ""), lang, **params)
        except KeyError:
            text = r.code
        lines.append(f"  [{t('hw.word.' + r.status, lang)}] {text}")
        if r.passed is False or details or r.status == "open":
            lines += [f"      - {d}" for d in r.details]
            if details:
                lines += [f"      - {row}" for row in r.params.get("rows", [])]
    failed = [r for r in results if r.passed is False]
    left_open = [item for r in results if r.status == "open" for item in r.open_items]
    key = "hw.report.summary_bad" if failed else "hw.report.summary_open" if left_open else "hw.report.summary_ok"
    lines.append(t(key, lang, id=board.id, profile=board.profile.id, count=len(failed), open=len(left_open), names=", ".join(left_open)))
    return "\n".join(lines)


def _show(value, lang: str):
    if isinstance(value, dict):
        return ", ".join(f"{k} {v}" for k, v in value.items()) or "0"
    if isinstance(value, (list, tuple)):
        return " x ".join(f"{v:g}" if isinstance(v, float) else str(v) for v in value)
    if value == "-":
        return t("hw.word.no_path", lang)
    return value


def format_build(result: BuildResult, build, lang: str = "en") -> str:
    lines = [t("hw.report.build_title", lang, build=result.build_id, board=result.board_id, part=build.target_part),
             "  " + t("hw.status_line", lang), t("hw.report.build_plan", lang) + ":"]
    plan = format_plan(result)
    lines += [f"  {row}" for row in plan] or ["  " + t("hw.report.build_none", lang)]
    lines.append(t("hw.report.build_lines", lang, used=len(result.service_lines), total=8))
    for line, what in result.service_lines.items():
        lines.append(f"  {line}: {what}")
    lines.append(t("hw.report.build_tried", lang, count=result.single_link_tried))
    order = {"error": 0, "incomplete": 1, "warning": 2, "info": 3}
    for f in sorted(result.findings, key=lambda f: order[f.severity]):
        lines.append(f"  [{t('hw.word.' + f.severity, lang)}] {t('hw.build.' + f.code, lang, **f.params)}")
    if not result.safe:
        lines.append(t("hw.report.build_unsafe", lang, count=len(result.errors)))
    elif result.verified:
        lines.append(t("hw.report.build_safe", lang))
    else:
        lines.append(t("hw.report.build_safe_incomplete", lang))
    return "\n".join(lines)


def _problems(exc: Exception) -> str:
    """The places and reasons of a validation error, one per line, without the pydantic wrapper text."""
    if isinstance(exc, ValidationError):
        return "\n".join(f"  - {'.'.join(str(x) for x in e['loc']) or '(file)'}: {e['msg']}" for e in exc.errors())
    return f"  - {exc}"


def _part_for(build, args):
    if getattr(args, "part", None):
        return load_part_file(args.part)
    try:
        from gencube.core import Catalogue

        cat = Catalogue(private=getattr(args, "private", None), use_private=not getattr(args, "public_only", False))
        if cat.has("part", build.target_part):
            from gencube.core.options import apply_options

            return apply_options(cat.part(build.target_part), build.target_options)
    except Exception:  # the catalogue is optional here; without a part the result is marked incomplete
        return None
    return None


def run(args, out=None) -> int:
    out = out or sys.stdout
    lang = getattr(args, "lang", "en") or "en"
    command = args.hw_command
    if command == "boards":
        for bid in board_ids():
            board = load_board(bid)
            print(f"{bid}\t{board.kind}\t{board.title.get(lang, '')}", file=out)
        return 0
    if command == "check":
        code = 0
        for bid in args.board or board_ids():
            profiles = [args.profile] if args.profile else load_board(bid).raw.get("profiles", ["GC-A"])
            for profile in profiles:
                board = load_board(bid, profile=profile)
                results = check_board(board)
                print(format_checks(board, results, lang, args.details), file=out)
                if any(r.passed is False for r in results):
                    code = 1
                elif code == 0 and any(r.status == "open" for r in results):
                    code = 2     # nothing fails, but a hazard is left open: not a pass
        return code
    if command == "build":
        # a file that cannot be read or does not follow its schema gives a translated message, never a traceback
        try:
            build = load_build(args.build_file)
        except (ValidationError, yaml.YAMLError, OSError, ValueError, TypeError) as exc:
            print(t("hw.error.invalid_file", lang, file=args.build_file, problems=_problems(exc)), file=sys.stderr)
            return 3
        try:
            part = _part_for(build, args)
            board = board_for(build)
        except (ValidationError, yaml.YAMLError, OSError, ValueError, TypeError) as exc:
            print(t("hw.error.invalid_file", lang, file=getattr(args, "part", None) or args.build_file, problems=_problems(exc)), file=sys.stderr)
            return 3
        result = apply_build(build, board, part)
        print(format_build(result, build, lang), file=out)
        return 0 if result.verified else 2 if result.safe else 1
    if command == "generate":
        from .export import write_all

        target = Path(args.output) if args.output else repo_root() / "hardware" / "electrical" / "generated"
        count = 0
        for bid in board_ids():
            count += len(write_all(load_board(bid), target))
        print(t("hw.report.generated", lang, count=count, path=target), file=out)
        return 0
    if command == "height":
        from .layout import height_budget

        board = load_board(args.board)
        if not (board.mechanical.get("height") or {}):
            print(t("hw.error.no_height", lang, id=board.id), file=sys.stderr)
            return 3
        budget = height_budget(board)
        print(t("hw.report.height_title", lang, id=board.id), file=out)
        for key, value, known in budget["rows"]:
            print(f"  {value:6.2f}  {t('hw.report.height_row.' + key, lang)}{'' if known else ' (?)'}", file=out)
        known = t("hw.report.height_known" if budget["all_values_known"] else "hw.report.height_unknown", lang)
        print(t("hw.report.height_total", lang, total=budget["pitch_with_blank_mm"], known=known), file=out)
        for pitch, extra in budget["extra_over_pitch_mm"].items():
            print("  " + t("hw.report.height_extra", lang, pitch=pitch, extra=extra), file=out)
        return 0
    if command == "kicad-check":
        from .kicad_tools import run_kicad_checks

        target = Path(args.output) if args.output else repo_root() / "hardware" / "electrical" / "generated"
        report = run_kicad_checks(target)
        print(report, file=out)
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
    args = build_parser(_language(argv)).parse_args(argv)
    return run(args)
