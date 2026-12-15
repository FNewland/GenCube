"""Command line of the configurator.

    python -m gencube.configurator design MISSION.yaml -o OUT_DIR
    python -m gencube.configurator families [--part ID ...] [--counts-only] [-o FILE]
    python -m gencube.configurator new-part ID [--kind board|unit] [-o FILE]
    python -m gencube.configurator check-part FILE [--install]
    python -m gencube.configurator form-factor SIZE

``register(subparsers, lang)`` adds the same commands under ``gencube configurator`` for the main command line.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ..core import Catalogue, GencubeError
from ..core.i18n import LANGS
from ..core.io import dump_model, read_yaml, to_yaml as dump_yaml, write_yaml
from ..core.values import local
from .custom import KINDS, check_part, format_check, new_part_template
from .design import Parameters, configure
from .families import adapter_families, families_text
from .formfactor import load_form_factor, number
from .render import to_markdown, to_yaml
from .text import fmt, t


def _add_commands(sub, lang: str) -> None:
    def h(key: str) -> str:
        return t(f"cli.help.{key}", lang)

    design = sub.add_parser("design", help=h("design"))
    design.add_argument("mission")
    design.add_argument("-o", "--output", help=h("output_dir"))
    design.add_argument("--pitch", type=float, help=h("pitch"))
    design.add_argument("--adapter-height", type=float, default=10.0, help=h("adapter_height"))
    design.add_argument("--end-allowance", type=float, default=20.0, help=h("end_allowance"))
    design.add_argument("--adapter-mass", type=float, default=25.0, help=h("adapter_mass"))
    design.add_argument("--harness-fraction", type=float, default=0.05, help=h("harness_fraction"))
    design.add_argument("--battery-class", choices=("2S", "4S"), help=h("battery_class"))
    design.add_argument("--dispenser", help=h("dispenser"))
    design.add_argument("--reorder", action="store_true", help=h("reorder"))
    design.add_argument("--adapters", action="store_true", help=h("adapters"))
    design.add_argument("--report-lang", choices=(*LANGS, "both"), default="both", help=h("report_lang"))

    fam = sub.add_parser("families", help=h("families"))
    fam.add_argument("--part", action="append", help=h("families_part"))
    fam.add_argument("--profile", default="GC-A", help=h("profile"))
    fam.add_argument("--counts-only", action="store_true", help=h("counts_only"))
    fam.add_argument("-o", "--output", help=h("output_file"))

    new = sub.add_parser("new-part", help=h("new_part"))
    new.add_argument("id")
    new.add_argument("--kind", choices=KINDS, default="board", help=h("kind"))
    new.add_argument("--vendor", default="Team", help=h("vendor"))
    new.add_argument("--model", help=h("model"))
    new.add_argument("--category", default="custom", help=h("category"))
    new.add_argument("--profile", default="GC-A", help=h("profile"))
    new.add_argument("-o", "--output", help=h("output_file"))

    chk = sub.add_parser("check-part", help=h("check_part"))
    chk.add_argument("file")
    chk.add_argument("--profile", default="GC-A", help=h("profile"))
    chk.add_argument("--install", action="store_true", help=h("install"))

    ff = sub.add_parser("form-factor", help=h("form_factor"))
    ff.add_argument("size")


def register(subparsers, lang: str = "en") -> None:
    """Add ``configurator`` with its commands to the main command line; the handler is ``run(args, out)``."""
    parser = subparsers.add_parser("configurator", help=t("cli.help.main", lang))
    _add_commands(parser.add_subparsers(dest="configurator_command", required=True), lang)
    parser.set_defaults(func=run)


def build_parser(lang: str = "en") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m gencube.configurator", description=t("cli.help.main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=t("cli.help.lang", lang))
    parser.add_argument("--root", help=t("cli.help.root", lang))
    parser.add_argument("--private", help=t("cli.help.private", lang))
    parser.add_argument("--public-only", action="store_true", help=t("cli.help.public_only", lang))
    _add_commands(parser.add_subparsers(dest="configurator_command", required=True), lang)
    return parser


def run(args, out=None) -> int:
    out = out or sys.stdout
    lang = getattr(args, "lang", "en")
    command = args.configurator_command
    if command == "new-part":
        text = new_part_template(args.id, args.kind, args.vendor, args.model, args.category, args.profile, lang)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
            print(t("cli.wrote", lang, path=args.output), file=out)
            print(t("cli.new_part_next", lang, path=args.output), file=out)
        else:
            print(text, file=out, end="")
        return 0
    cat = Catalogue(root=getattr(args, "root", None), private=getattr(args, "private", None), use_private=not getattr(args, "public_only", False))
    if command == "check-part":
        result = check_part(cat, args.file, args.profile, lang)
        print(format_check(result, lang), file=out)
        if args.install and result["valid"]:
            raw = read_yaml(args.file)
            path = cat.write_private_overlay("part", raw["id"], {k: v for k, v in raw.items() if k not in ("schema", "id")}, header="Team part stored by gencube.configurator check-part --install.", replace=True)
            print(t("cli.installed", lang, part=raw["id"], path=str(path)), file=out)
        return 0 if result["ready"] else 1
    if command == "form-factor":
        ff = load_form_factor(cat.root, args.size)
        print(t("cli.ff_title", lang, size=str(ff.size)), file=out)
        if ff.note:
            print(local(ff.note, lang), file=out)
        for name in ("rail_length_mm", "cross_section_mm", "mass_max_kg", "cog_limit_mm", "protrusion_max_mm", "rf_silence_min", "deployables_wait_min", "deployment_switches_min", "rf_inhibits_min", "deployable_inhibits_min"):
            value = getattr(ff.cds, name)
            shown = number(value)
            print(f"  {name}: {fmt(float(shown) if isinstance(shown, (int, float)) else shown, lang, 1)}  [{value.confidence if value else 'unknown'}]", file=out)
        for key, disp in ff.dispensers.items():
            print(t("cli.ff_dispenser", lang, slot=key, name=local(disp.name, lang), rail=(" - ".join(fmt(float(v), lang, 1) for v in number(disp.rail_length_mm)) if isinstance(number(disp.rail_length_mm), list) else fmt(number(disp.rail_length_mm), lang, 1)), mass=fmt(number(disp.mass_max_kg), lang, 2)), file=out)
        return 0
    if command == "families":
        result = adapter_families(cat, args.part, args.profile)
        text = families_text(result, lang, names=not args.counts_only)
        if args.output:
            Path(args.output).write_text(text, encoding="utf-8")
            print(t("cli.wrote", lang, path=args.output), file=out)
        else:
            print(text, file=out, end="")
        return 0
    if command == "design":
        params = Parameters(pitch_mm=args.pitch, adapter_height_mm=args.adapter_height, end_allowance_mm=args.end_allowance, adapter_mass_g=args.adapter_mass,
                            harness_fraction=args.harness_fraction, battery_class=args.battery_class, dispenser=args.dispenser, reorder=args.reorder)
        design = configure(cat, args.mission, params)
        summary = design.report["summary"]
        print(t("cli.design_line", lang, id=design.mission.id, status=local(design.report["completeness"]["text"], lang)), file=out)
        print(t("cli.design_counts", lang, errors=summary["errors"], warnings=summary["warnings"], notes=summary["notes"]), file=out)
        for note in design.notes:
            if note.severity == "error":
                print("  " + t("cli.error_line", lang, text=note.text(lang)), file=out)
        if args.output:
            folder = Path(args.output)
            folder.mkdir(parents=True, exist_ok=True)
            stem = design.mission.id
            written = [folder / f"{stem}.design.yaml"]
            written[0].write_text(to_yaml(design), encoding="utf-8")
            for report_lang in (LANGS if args.report_lang == "both" else (args.report_lang,)):
                path = folder / f"{stem}.design.{report_lang}.md"
                path.write_text(to_markdown(design, report_lang), encoding="utf-8")
                written.append(path)
            if args.adapters:
                (folder / "adapters").mkdir(exist_ok=True)
                for build in design.builds.values():
                    if str(build.blank) != "none":
                        path = folder / "adapters" / f"{build.id}.yaml"
                        write_yaml(path, dump_model(build), header="Adapter build proposed by gencube.configurator. A draft: not verified.")
                        written.append(path)
            for path in written:
                print(t("cli.wrote", lang, path=str(path)), file=out)
            if design.report["data_tiers"]["private_data_used"]:
                print(t("cli.private_warning", lang), file=out)
        return 1 if summary["errors"] else 0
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
    args = build_parser(_language(argv)).parse_args(argv)
    try:
        return run(args, out)
    except GencubeError as exc:
        print(t("cli.error", args.lang, message=exc.message(args.lang)), file=sys.stderr)
        return 2


_ = dump_yaml  # re-exported for callers that print a design mapping

if __name__ == "__main__":
    sys.exit(main())
