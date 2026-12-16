"""Command line of gencube.mech: ``python -m gencube.mech <command>``.

The lead wires :func:`register` into the ``gencube`` command.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .i18n import LANGS, t, text


def _fmt(x: float, digits: int = 1) -> str:
    if x == float("inf"):
        return "inf"
    return f"{x:.{digits}f}"


# -- commands --------------------------------------------------------------------------------------

def cmd_board(args, lang: str) -> int:
    from .board import board_mode, steinberg_allowable_mm
    from .loads import design_acceleration, G0
    from .data import load, val
    import math

    print(t("status.notice", lang))
    print(t("board.header", lang))
    q = val(load("loads")["design_case"]["q_board"])
    for mass in args.mass or [None, 60, 100, 150, 250]:
        r = board_mode(mass)
        acc = design_acceleration(r.nominal_point_hz, q)
        defl = acc.random_peak_g * G0 / (2 * math.pi * r.nominal_point_hz) ** 2 * 1000
        print(t("board.row", lang, mass=_fmt(r.mass_g), lower=_fmt(r.lower_hz, 0), point=_fmt(r.nominal_point_hz, 0), clamped=_fmt(r.nominal_clamped_hz, 0),
                upper=_fmt(r.upper_hz, 0), overlap=t("word.yes" if r.overlaps_published else "word.no", lang), defl=_fmt(defl, 2)))
    print(t("board.steinberg", lang, z=_fmt(steinberg_allowable_mm(90.17, 25.4), 2)))
    print(t("board.note", lang))
    return 0


def cmd_bolt(args, lang: str) -> int:
    from .stack import Cage, bolt_check, preload_budget, tapped_hole_check

    cage = Cage.from_data(args.pitch)
    print(t("status.notice", lang))
    for torque in args.torque or [1.0, 1.22]:
        for mat in ("a4-80", "a2-70"):
            b = preload_budget(cage, args.length, args.boards, torque_nm=torque)
            c = bolt_check(cage, b, rod_material=mat)
            print(t("bolt.row", lang, torque=_fmt(torque, 2), material=mat, nominal=_fmt(b.nominal_n, 0), fmin=_fmt(b.min_launch_n, 0), fmax=_fmt(b.max_launch_n, 0),
                    util=_fmt(c.utilisation_nominal, 2), mos_y=_fmt(c.mos_rod_yield, 2), mos_u=_fmt(c.mos_rod_ultimate, 2), mos_n=_fmt(c.mos_nut_thread, 2),
                    mos_s=_fmt(c.mos_spacer_yield, 2), bearing=_fmt(c.bearing_stress_board_mpa, 0)))
        b = preload_budget(cage, args.length, args.boards, torque_nm=torque)
        print(t("bolt.orbit", lang, torque=_fmt(torque, 2), dt=_fmt(b.delta_t_k, 0), change=_fmt(b.thermal_change_n, 0), fmin=_fmt(b.min_orbit_n, 0), fmax=_fmt(b.max_orbit_n, 0),
                embed=_fmt(b.embedment_loss_n, 0)))
    tap = tapped_hole_check(1.22, 3.6)
    print(t("bolt.tapped", lang, torque="1.22", engagement="3.6", mos_t=_fmt(tap["mos_plate_thread"], 2), mos_y=_fmt(tap["mos_screw_yield"], 2)))
    tap = tapped_hole_check(1.0, 3.0)
    print(t("bolt.tapped", lang, torque="1.00", engagement="3.0", mos_t=_fmt(tap["mos_plate_thread"], 2), mos_y=_fmt(tap["mos_screw_yield"], 2)))
    return 0


def cmd_envelope(args, lang: str) -> int:
    from . import envelope as env

    if args.write:
        path = env.write_envelope(args.pitch)
        print(t("envelope.written", lang, path=str(path)))
    doc = env.envelope()
    print(t("status.notice", lang))
    print(t("envelope.loads", lang, spectrum=doc["loads"]["spectrum"], grms=doc["loads"]["grms"], qs=doc["loads"]["quasi_static_g"], q=doc["loads"]["q_stack_lateral"],
            target=doc["target_first_mode_hz"]))
    fos = doc["factors_of_safety"]
    print(t("envelope.fos", lang, y=fos["yield"]["value"], u=fos["ultimate"]["value"], g=fos["gapping"]["value"], s=fos["slip"]["value"]))
    for band_id, band in doc["bands"].items():
        if args.band and band_id != args.band:
            continue
        print()
        print(t("envelope.band", lang, band=band_id, profile=band["profile"], sizes=", ".join(band["sizes"]), pitch=band["pitch_mm"],
                fmin=band["preload"]["min_launch_n"], fmax=band["preload"]["max_launch_n"], station=band["station_mass_limit_g"], total=band["stack_mass_limit_axial_g"]))
        print(t("envelope.head", lang))
        for row in band["spans"]:
            a, b = row["no_gapping"], row["partial_opening"]
            print(t("envelope.row", lang, k=row["boards_between_ties"], span=row["span_mm"], each=a["max_mass_per_board_g"], mid=a["max_mass_midspan_g"],
                    f=a["first_mode_at_limit_hz"], acc=a["design_acceleration_at_limit_g"], gov=t("gov." + a["governing"], lang),
                    each2=b["max_mass_per_board_g"], mid2=b["max_mass_midspan_g"]))
    print()
    print(t("envelope.record", lang, criterion=t("criterion." + doc["criterion_of_record"], lang)))
    return 0


def stack_result_lines(result, info: dict, lang: str) -> list[str]:
    """The text report of one stack check, line by line: the same lines ``check-stack`` prints."""
    lines: list[str] = []
    add = lines.append
    add(t("status.notice", lang))
    add(t("check.header", lang, band=result.band, criterion=t("criterion." + result.criterion, lang), length=_fmt(result.stack_length_mm), mass=_fmt(result.total_mass_g, 0)))
    for sp in result.spans:
        add(t("check.span", lang, lo=_fmt(sp.lower_mm), hi=_fmt(sp.upper_mm), stations=", ".join(sp.stations) or "-", mass=_fmt(sp.mass_g, 0),
                eq=_fmt(sp.equivalent_midspan_mass_g, 0), limit="-" if sp.table_limit_midspan_g is None else _fmt(sp.table_limit_midspan_g, 0),
                f=_fmt(sp.first_mode_lower_bound_hz, 0), acc=_fmt(sp.design_acceleration_g, 0), mos=_fmt(sp.mos_joint, 2), mosf=_fmt(sp.mos_frequency, 2),
                verdict=t("word.pass" if sp.ok else "word.fail", lang)))
    if info.get("masses_given"):
        add(t("check.masses_given", lang, masses=", ".join(f"{name} {_fmt(mass, 0)} g" for name, mass in info["masses_given"])))
    if result.ok:
        add(t("check.ok", lang))
    for a in result.actions:
        params = dict(a.params)
        if a.kind == "use_tied_tray":
            key = "action.use_tied_tray_" + params.pop("reason")
            add(t(key, lang, station=a.station, z=_fmt(a.z_mm), mass=_fmt(params["mass_g"], 0), limit="-" if params["limit_g"] is None else _fmt(params["limit_g"], 0)))
        elif a.kind == "add_tie":
            add(t("action.add_tie", lang, z=_fmt(a.z_mm), below=params["below"], above=params["above"]))
        elif a.kind == "upload_mass":
            add(t("action.upload_mass", lang, station=a.station, assumed=_fmt(params["assumed_g"], 0)))
        elif a.kind == "shorten_stack":
            add(t("action.shorten_stack", lang, length=_fmt(params["length_mm"]), limit=_fmt(params["limit_mm"])))
        elif a.kind == "reduce_mass":
            add(t("action.reduce_mass", lang, mass=_fmt(params["mass_g"], 0), limit=_fmt(params["limit_g"], 0)))
    if result.proposed_ties_mm or result.proposed_tied_trays:
        add(t("check.after", lang, n=len(result.proposed_ties_mm), trays=len(result.proposed_tied_trays),
                worst=_fmt(min(sp.mos_joint for sp in result.spans_after), 2)))
    if not result.complete:
        add(t("check.incomplete", lang))
    return lines


def print_stack_result(result, info: dict, lang: str) -> None:
    for line in stack_result_lines(result, info, lang):
        print(line)


def _masses(text: str) -> list[float | None]:
    return [None if m in ("?", "none") else float(m) for m in text.split(",") if m]


def cmd_check_stack(args, lang: str) -> int:
    from .envelope import check_stack, layout
    from .mission import check_mission

    if args.mission:
        from .mission import MassCountError, stack_names

        lang = lang or "en"
        names = [args.stack] if args.stack else (stack_names(args.mission, root=args.root) or [None])
        given = _masses(args.masses) if args.masses else None
        if given is not None and len(names) > 1:   # one list of masses describes one stack
            raise ValueError(t("check.masses_one_stack", lang))
        worst = 0
        for name in names:  # every stack of the mission is checked, never only the first
            try:
                result, info = check_mission(args.mission, root=args.root, ties_mm=args.tie, criterion=args.criterion, stack=name, masses_g=given)
            except MassCountError as exc:
                raise ValueError(t("check.masses_count", lang, given=exc.given, stations=exc.stations, stack=exc.stack)) from exc
            print_stack_result(result, info, lang)
            worst = max(worst, 0 if result.ok and result.complete else 1)
        return worst
    stations, length = layout(_masses(args.masses or ""))
    result, info = check_stack(stations, length, band_id=args.band or "gc-a", size=args.size, ties_mm=args.tie, criterion=args.criterion), {}
    print_stack_result(result, info, lang)
    return 0 if result.ok and result.complete else 1


def cmd_pitch(args, lang: str) -> int:
    from .pitch import pitch_table, proposal

    print(t("status.notice", lang))
    print(t("pitch.head", lang))
    for r in pitch_table():
        a = r.adapter
        print(t("pitch.row", lang, pitch=r.label, spacer=_fmt(r.spacer_length_mm, 2), eng=_fmt(r.engagement_mm, 2), over=_fmt(r.engagement_over_catalogue_max_mm, 2),
                top=_fmt(r.top_limit_with_4mm_below_mm, 2), lc=t("word.yes" if r.fits_librecube_heights else "word.no", lang), n=r.boards_per_1u,
                n1=r.boards_per_1u_with_one_blank, tie=_fmt(r.tie_plate_band_mm, 2),
                blank=(t("pitch.blank_fits", lang, pair=_fmt(a.pair_pitch_mm, 2), low=_fmt(a.lower_engagement_mm, 2), up=_fmt(a.upper_engagement_mm, 2), post=_fmt(a.header_post_mm, 2))
                       if a.fits else t("word.no", lang))))
    p = proposal()
    lo, hi = p["catalogue_compliant_pitch_range_mm"]
    print(t("pitch.range", lang, lo=_fmt(lo, 2), hi=_fmt(hi, 2)))
    print(t("pitch.proposal", lang, pitch=p["pitch_mm"]))
    return 0


def cmd_thermal(args, lang: str) -> int:
    from .thermal import reference_bracket, tie_as_t1

    r = tie_as_t1()
    print(t("status.notice", lang))
    print(t("thermal.result", lang, low=_fmt(r.low_w_k, 3), high=_fmt(r.high_w_k, 3), ideal=_fmt(r.conduction_only_w_k, 3), wlow=_fmt(r.capacity_low_w, 1),
            whigh=_fmt(r.capacity_high_w, 1), rise=_fmt(r.allowed_rise_k, 0)))
    print(t("thermal.check", lang, value=_fmt(reference_bracket(), 3)))
    print(t("thermal.measure", lang))
    return 0


def cmd_parts(args, lang: str) -> int:
    from .parts import reference_parts

    print(t("status.notice", lang))
    from .board import tray_first_mode
    from .data import load, val

    target = val(load("loads")["targets"]["tray_first_mode_hz"])
    for p in reference_parts():
        if p.kind == "stack_cage":
            print(t("parts.row_cage", lang, id=p.part_id, kind=t("kind." + p.kind, lang), size=" x ".join(f"{v:g}" for v in p.size_mm), mass=_fmt(p.mass_g()),
                    boards=p.boards))
            continue
        print(t("parts.row", lang, id=p.part_id, kind=t("kind." + p.kind, lang), size=" x ".join(f"{v:g}" for v in p.size_mm), mass=_fmt(p.mass_g()),
                alt=t("parts.alt", lang, mass=_fmt(p.mass_g("al7075-t7351"))), flag=t("parts.placeholder", lang) if p.placeholder else ""))
        if p.kind == "unit_tray":
            f = tray_first_mode(p.thickness, p.parameters["unit_mass_g"], tuple(p.parameters["unit_centre_mm"]))
            print(t("parts.tray_mode", lang, unit=p.parameters["unit_pattern"], mass=_fmt(p.parameters["unit_mass_g"], 0), f=_fmt(f, 0), target=_fmt(target, 0),
                    verdict=t("word.pass" if f >= target else "word.fail", lang)))
    return 0


def cmd_build(args, lang: str) -> int:
    from . import drawings, records
    from .data import repo_root

    base = Path(args.out) if args.out else repo_root() / "hardware" / "mechanical"
    out = drawings.write_all(base / "drawings")
    print(t("build.drawings", lang, n=len(out), path=str(base / "drawings")))
    out = records.write_records(base / "records")
    print(t("build.records", lang, n=len(out), path=str(base / "records")))
    if not args.out:
        from . import docsgen

        # the catalogue holds a copy of each record, so that the configurator sees the masses (one source: this generator)
        copies = records.write_records(repo_root() / "catalogue" / "parts")
        print(t("build.records", lang, n=len(copies), path=str(repo_root() / "catalogue" / "parts")))

        records.write_upload_list(base)
        print(t("build.upload", lang, path=str(base / "UPLOAD_LIST.md")))
        docs = docsgen.write_all()
        print(t("build.docs", lang, n=len(docs), path=str(docs[0].parent)))
    try:
        from . import cad

        out = cad.export_all(base / "cad" / "step")
        print(t("build.step", lang, n=len(out), path=str(base / "cad" / "step")))
    except ImportError:
        print(t("build.no_cadquery", lang))
    return 0


COMMANDS = {
    "board": cmd_board, "bolt": cmd_bolt, "envelope": cmd_envelope, "check-stack": cmd_check_stack, "pitch": cmd_pitch,
    "thermal": cmd_thermal, "parts": cmd_parts, "build": cmd_build,
}


def register(subparsers, lang: str = "en") -> None:
    """Add the ``mech`` command group to a parser of the main ``gencube`` command."""
    mech = subparsers.add_parser("mech", help=t("cli.help.main", lang))
    _add_commands(mech.add_subparsers(dest="mech_command", required=True), lang)
    mech.set_defaults(func=lambda args: COMMANDS[args.mech_command](args, getattr(args, "lang", lang)))


def _add_commands(sub, lang: str) -> None:
    def h(key: str) -> str:
        return t(f"cli.help.{key}", lang)

    p = sub.add_parser("board", help=h("board"))
    p.add_argument("--mass", type=float, action="append", help=h("mass"))
    p = sub.add_parser("bolt", help=h("bolt"))
    p.add_argument("--torque", type=float, action="append", help=h("torque"))
    p.add_argument("--pitch", type=float, default=None, help=h("pitch_opt"))
    p.add_argument("--length", type=float, default=89.6, help=h("length"))
    p.add_argument("--boards", type=int, default=6, help=h("boards"))
    p = sub.add_parser("envelope", help=h("envelope"))
    p.add_argument("--write", action="store_true", help=h("write"))
    p.add_argument("--pitch", type=float, default=None, help=h("pitch_opt"))
    p.add_argument("--band", help=h("band"))
    p = sub.add_parser("check-stack", help=h("check"))
    p.add_argument("mission", nargs="?", help=h("mission"))
    p.add_argument("--stack", help=h("stack"))
    p.add_argument("--masses", help=h("masses"))
    p.add_argument("--tie", type=float, action="append", help=h("tie"))
    p.add_argument("--band", help=h("band"))
    p.add_argument("--size", help=h("size"))
    p.add_argument("--criterion", choices=("no_gapping", "partial_opening"), help=h("criterion"))
    p.add_argument("--root", help=h("root"))
    sub.add_parser("pitch", help=h("pitch"))
    sub.add_parser("thermal", help=h("thermal"))
    sub.add_parser("parts", help=h("parts"))
    p = sub.add_parser("build", help=h("build"))
    p.add_argument("--out", help=h("out"))


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    lang = "en"
    if "--lang" in argv:
        i = argv.index("--lang")
        if i + 1 < len(argv) and argv[i + 1] in LANGS:
            lang = argv[i + 1]
    parser = argparse.ArgumentParser(prog="python -m gencube.mech", description=t("cli.help.main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=t("cli.help.lang", lang))
    _add_commands(parser.add_subparsers(dest="command", required=True), lang)
    args = parser.parse_args(argv)
    try:
        return COMMANDS[args.command](args, args.lang)
    except Exception as exc:  # the core raises its own error types for a missing or invalid file
        if type(exc).__name__ not in ("FileNotFoundError", "ValueError", "KeyError", "DataError", "GencubeError", "ValidationError", "RefError"):
            raise
        print(t("cli.error", args.lang, detail=str(exc)), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
