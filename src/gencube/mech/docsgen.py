"""Generated tables for docs/hardware/mechanical: stack envelope, pitch options, part masses.

Written by ``python -m gencube.mech build`` so the numbers in the documents follow the data files.
"""

from __future__ import annotations

from pathlib import Path

from .data import repo_root
from .i18n import LANGS, t


def _name(stem: str, lang: str) -> str:
    return f"{stem}.md" if lang == "en" else f"{stem}.{lang}.md"


def envelope_table(lang: str) -> str:
    from .envelope import envelope

    doc = envelope()
    fos = doc["factors_of_safety"]
    out = [f"# {t('doc.envelope.title', lang)}", "", t("doc.generated", lang), "", t("status.notice", lang), "",
           t("envelope.loads", lang, spectrum=doc["loads"]["spectrum"], grms=doc["loads"]["grms"], qs=doc["loads"]["quasi_static_g"],
             q=doc["loads"]["q_stack_lateral"], target=doc["target_first_mode_hz"]), "",
           t("envelope.fos", lang, y=fos["yield"]["value"], u=fos["ultimate"]["value"], g=fos["gapping"]["value"], s=fos["slip"]["value"]), "",
           t("envelope.record", lang, criterion=t("criterion." + doc["criterion_of_record"], lang)), ""]
    for band_id, band in doc["bands"].items():
        out += [f"## {t('doc.envelope.band', lang, band=band_id, profile=band['profile'], sizes=', '.join(band['sizes']))}", "",
                t("doc.envelope.band_text", lang, pitch=band["pitch_mm"], fmin=band["preload"]["min_launch_n"], fmax=band["preload"]["max_launch_n"],
                  torque=band["preload"]["torque_nm"], station=band["station_mass_limit_g"], total=band["stack_mass_limit_axial_g"],
                  lengths=", ".join(f"{k} {v:g} mm" for k, v in band["stack_length_max_mm"].items()),
                  m1=band["column_moment_allowable_nm"]["no_gapping"], m2=band["column_moment_allowable_nm"]["partial_opening"]), "",
                t("doc.envelope.head", lang), "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for row in band["spans"]:
            a, b = row["no_gapping"], row["partial_opening"]
            out.append(f"| {row['boards_between_ties']} | {row['span_mm']:g} | {a['max_mass_per_board_g']:g} | {a['max_span_mass_spread_g']:g} | {a['max_mass_midspan_g']:g} "
                       f"| {a['first_mode_at_limit_hz']:g} | {a['design_acceleration_at_limit_g']:g} | {b['max_mass_per_board_g']:g} | {b['max_mass_midspan_g']:g} |")
        out.append("")
    out += [t("doc.envelope.reading", lang), ""]
    return "\n".join(out)


def pitch_table_md(lang: str) -> str:
    from .pitch import pitch_table, proposal

    out = [f"# {t('doc.pitch.title', lang)}", "", t("doc.generated", lang), "", t("status.notice", lang), "", t("doc.pitch.head", lang),
           "|---|---:|---:|---:|---:|---|---:|---:|---:|---|"]
    yes, no = t("word.yes", lang), t("word.no", lang)
    for r in pitch_table():
        a = r.adapter
        blank = t("pitch.blank_fits", lang, pair=f"{a.pair_pitch_mm:.2f}", low=f"{a.lower_engagement_mm:.2f}", up=f"{a.upper_engagement_mm:.2f}",
                  post=f"{a.header_post_mm:.2f}") if a.fits else no
        out.append(f"| {r.label} | {r.spacer_length_mm:.2f} | {r.engagement_mm:.2f} | {r.engagement_over_catalogue_max_mm:+.2f} | {r.top_limit_with_4mm_below_mm:.2f} "
                   f"| {yes if r.fits_librecube_heights else no} | {r.boards_per_1u} | {r.boards_per_1u_with_one_blank} | {r.tie_plate_band_mm:.2f} | {blank} |")
    p = proposal()
    lo, hi = p["catalogue_compliant_pitch_range_mm"]
    out += ["", t("pitch.range", lang, lo=f"{lo:.2f}", hi=f"{hi:.2f}"), "", t("pitch.proposal", lang, pitch=p["pitch_mm"]), ""]
    return "\n".join(out)


def mass_table(lang: str) -> str:
    from .board import tray_first_mode
    from .parts import reference_parts

    out = [f"# {t('doc.mass.title', lang)}", "", t("doc.generated", lang), "", t("status.notice", lang), "", t("doc.mass.head", lang), "|---|---|---|---:|---:|---|"]
    for p in reference_parts():
        alt = "-" if p.kind == "stack_cage" else f"{p.mass_g('al7075-t7351'):.1f}"
        note = t("doc.mass.placeholder", lang) if p.placeholder else ""
        if p.kind == "stack_cage":
            note = t("doc.mass.cage", lang, boards=p.boards)
        if p.kind == "unit_tray":
            f = tray_first_mode(p.thickness, p.parameters["unit_mass_g"], tuple(p.parameters["unit_centre_mm"]))
            note += " " + t("doc.mass.tray", lang, unit=p.parameters["unit_pattern"], mass=f"{p.parameters['unit_mass_g']:g}", f=f"{f:.0f}")
        out.append(f"| `{p.part_id}` | {t('kind.' + p.kind, lang)} | {' x '.join(f'{v:g}' for v in p.size_mm)} | {p.mass_g():.1f} | {alt} | {note.strip()} |")
    out += ["", t("doc.mass.note", lang), ""]
    return "\n".join(out)


def write_all(folder: Path | None = None) -> list[Path]:
    folder = folder or repo_root() / "docs" / "hardware" / "mechanical"
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for lang in LANGS:
        for stem, fn in (("ENVELOPE_TABLE", envelope_table), ("PITCH_TABLE", pitch_table_md), ("PARTS_AND_MASS", mass_table)):
            path = folder / _name(stem, lang)
            path.write_text(fn(lang), encoding="utf-8")
            out.append(path)
    return out
