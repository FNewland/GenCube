"""Catalogue-ready part records of the mechanical adapters, and the list of vendor dimensions to upload.

Records are written under ``hardware/mechanical/records`` for stream A to import; this module does not
touch ``catalogue/``. Every record states: unbuilt, unverified, not for flight.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .data import load, repo_root
from .i18n import LANGS, t, text
from .parts import BracketPart, CageAssembly, PlatePart, reference_parts

STATUS_EN = "Unbuilt, unverified, not for flight."
LICENCE = "CERN-OHL-P-2.0"
REVISION = "A0 (design only, unbuilt)"

_SUMMARY = {
    "stack_cage": {"en": "Stack cage for one band: four M3 rods at the PC/104 hole coordinates with spacers for one pitch, in one orientation. Unbuilt, unverified, not for flight.",
                   "fr": "Cage d'empilement pour une bande : quatre tiges M3 aux coordonnées des trous PC/104 avec des entretoises pour un seul pas, dans une seule orientation. Non construit, non vérifié, pas pour le vol."},
    "end_adapter": {"en": "End adapter plate between the stack cage and the end frame of a structure, with a parametric interface pattern. Unbuilt, unverified, not for flight.",
                    "fr": "Plaque d'adaptation entre la cage d'empilement et le cadre d'extrémité d'une structure, à motif d'interface paramétrique. Non construit, non vérifié, pas pour le vol."},
    "mid_stack_tie": {"en": "Mid-stack tie frame: ties the four rods to the structure wall between two boards and serves as the class T1 thermal bracket. Unbuilt, unverified, not for flight.",
                      "fr": "Cadre d'attache intermédiaire : relie les quatre tiges à la paroi de la structure entre deux cartes et sert d'équerre thermique de classe T1. Non construit, non vérifié, pas pour le vol."},
    "unit_tray": {"en": "Unit tray on the PC/104 pattern with the bolt pattern of one unit family. Unbuilt, unverified, not for flight.",
                  "fr": "Plateau d'équipement au motif PC/104 avec le motif de fixation d'une famille d'équipements. Non construit, non vérifié, pas pour le vol."},
    "panel_bracket": {"en": "Panel bracket with a parametric panel pattern; one bracket per fixing point of a panel. Unbuilt, unverified, not for flight.",
                      "fr": "Équerre de panneau à motif paramétrique ; une équerre par point de fixation d'un panneau. Non construit, non vérifié, pas pour le vol."},
}


def _measure(item_en: str, item_fr: str, key: str) -> dict[str, Any]:
    return {"item": key, "how_to_obtain": "measure", "note": {"en": item_en, "fr": item_fr}}


def _drawing_needs(part: Any) -> list[dict[str, Any]]:
    needs: list[dict[str, Any]] = []
    if isinstance(part, PlatePart) and part.kind == "unit_tray":
        pat = load("unit_patterns")["patterns"][part.parameters["unit_pattern"]]
        for n in pat.get("needs_upload", []):
            needs.append({"item": "unit_mounting_pattern", "vendor_document": n.get("vendor_document"), "how_to_obtain": n.get("how_to_obtain", "unknown"),
                          "note": n["item"]})
    elif isinstance(part, PlatePart) and part.kind in ("end_adapter", "mid_stack_tie"):
        keys = ("stack_mount_holes", "internal_envelope", "rod_data") if part.kind == "end_adapter" else ("mid_height_features", "internal_envelope")
        for item in load("interface_patterns")["common_upload_items"]["structure"]:
            if item["key"] in keys:
                needs.append({"item": item["key"], "vendor_document": "Structure interface control document of the chosen vendor",
                              "how_to_obtain": "vendor_request", "note": item["item"]})
    elif isinstance(part, BracketPart):
        for item in load("interface_patterns")["common_upload_items"]["panel"][:2]:
            needs.append({"item": item["key"], "vendor_document": "Panel interface control document of the chosen vendor",
                          "how_to_obtain": "vendor_request", "note": item["item"]})
    return needs


def part_record(part: Any) -> dict[str, Any]:
    """One ``gencube.part/1`` record for a mechanical part definition."""
    is_cage = isinstance(part, CageAssembly)
    mass_6061 = round(part.mass_g(), 1)
    mass_note = "Computed from the parametric volume; no hardware weighed."
    if not is_cage:
        mass_note += f" Aluminium 6061-T6. In 7075-T7351: {part.mass_g('al7075-t7351'):.1f} g."
    else:
        mass_note += " Rods at 0.0495 g/mm, 6061-T6 spacers, four steel nuts; boards not included."
    needs = _drawing_needs(part)
    drawing_status = "partial" if (needs or part.placeholder) else "complete"
    grounding_needs = [_measure("Bonding resistance from this part to the structure, four-wire, on first hardware (goal 2.5 mohm per joint, 20 mohm to the ground reference point).",
                                "Résistance de liaison de cette pièce à la structure, en quatre fils, sur le premier matériel (objectif 2,5 mohm par joint, 20 mohm jusqu'au point de référence de masse).",
                                "bonding_resistance")]
    thermal: dict[str, Any] = {"status": "not_applicable"}
    if part.kind in ("mid_stack_tie", "stack_cage", "panel_bracket"):
        thermal = {"status": "missing", "needs_upload": [_measure(
            "Joint conductance of the stack path in vacuum for the chosen spacer, plating and torque (published range 0.05 to 1.04 W/K per board).",
            "Conductance de joint du chemin d'empilement sous vide pour l'entretoise, le traitement et le couple retenus (plage publiée de 0,05 à 1,04 W/K par carte).",
            "stack_joint_conductance")]}
    record: dict[str, Any] = {
        "schema": "gencube.part/1",
        "id": part.part_id,
        "identity": {"vendor": "GenCube", "model": part.title["en"], "variant": part.part_id.split(".", 3)[-1] if part.part_id.count(".") >= 3 else None,
                     "revision": REVISION},
        "category": "structure" if is_cage else "mechanical_adapter",
        "summary": _SUMMARY[part.kind],
        "open_hardware": True,
        "licence": LICENCE,
        "provenance": {"source": {"title": "GenCube mechanical design files, hardware/mechanical", "rev": "2026-12-15", "licence": LICENCE,
                                  "note": STATUS_EN + " Generated by gencube.mech.records from the parametric definition."},
                       "confidence": "derived"},
        "stack": {"type": "none"},
        "mechanical": {
            "size_mm": {"value": part.size_mm, "unit": "mm"},
            "hole_pattern": "pc104" if not isinstance(part, BracketPart) else None,
            "mounting": text({"en": "On the four M3 rods of the stack cage" if not isinstance(part, BracketPart) else "One M3 screw on leg A; panel pattern on leg B"}),
            "mass": {"value": mass_6061, "unit": "g", "note": mass_note},
            "drawing": f"hardware/mechanical/drawings/{part.part_id}.svg; hardware/mechanical/cad/step/{part.part_id}.step",
        },
        "thermal": {"thermal_class": "T1" if part.kind == "mid_stack_tie" else "unknown"},
        "grounding": {"grounding_class": "isolated",
                      "note": "Structure metal with no connection to 0 V. Faying surfaces conversion coated (MIL-DTL-5541 Class 3); no anodised washers in the bond path."},
        "export_control": {"status": "none_known", "basis": "Machined aluminium and stainless hardware of GenCube's own design. Not guaranteed; check with the authority concerned."},
        "completeness": {
            "pins": {"status": "not_applicable"},
            "electrical_limits": {"status": "not_applicable"},
            "grounding": {"status": "partial", "needs_upload": grounding_needs},
            "command_set": {"status": "not_applicable"},
            "mechanical_drawing": {"status": drawing_status, **({"needs_upload": needs} if needs else {})},
            "thermal_limits": thermal,
            "inhibits": {"status": "not_applicable"},
        },
        "notes": [STATUS_EN] + [n["en"] for n in part.notes if n.get("en")]
        + [f"Parameters: {', '.join(f'{k}={v}' for k, v in part.parameters.items() if v is not None)}"],
    }
    if not is_cage:
        record["mechanical"]["adapter_kind"] = part.kind
    record["mechanical"]["joins"] = list(part.joins)
    record["mechanical"] = {k: v for k, v in record["mechanical"].items() if v is not None}
    record["identity"] = {k: v for k, v in record["identity"].items() if v is not None}
    return record


def write_records(folder: Path | None = None) -> list[Path]:
    folder = folder or repo_root() / "hardware" / "mechanical" / "records"
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for part in reference_parts():
        rec = part_record(part)
        path = folder / f"{rec['id']}.yaml"
        header = (f"# Mechanical part record for stream A to import into catalogue/parts. GENERATED by `python -m gencube.mech records`.\n"
                  f"# {STATUS_EN} Licence of the design: {LICENCE}.\n")
        path.write_text(header + yaml.safe_dump(rec, sort_keys=False, allow_unicode=True, width=140), encoding="utf-8")
        out.append(path)
    return out


# -- upload list -----------------------------------------------------------------------------------

def upload_list() -> dict[str, Any]:
    """What must be measured or uploaded per structure vendor, panel vendor and example unit."""
    ip = load("interface_patterns")
    common = ip["common_upload_items"]
    doc: dict[str, Any] = {
        "schema": "gencube.mech.upload_list/1",
        "status": "No structure or panel vendor publishes its hole pattern as coordinates. Each adapter stays parametric until these items are uploaded to the private store or measured.",
        "provenance": {"source": {"title": "GenCube research note 10, sections A1.2, A4 and A5.5; data/mech/interface_patterns.yaml and unit_patterns.yaml"}, "confidence": "derived"},
        "structure_vendors": {}, "panel_vendors": {}, "units": {},
    }
    for vid, v in ip["structure_vendors"].items():
        items = [{"key": c["key"], "item": c["item"]} for c in common["structure"]]
        items += [{"key": f"extra_{i + 1}", "item": e} for i, e in enumerate(v.get("extra_items", []))]
        doc["structure_vendors"][vid] = {"name": v["name"], "known": v.get("known"), "vendor_document": v["vendor_document"],
                                         "how_to_obtain": v["how_to_obtain"], "pattern_status": v["pattern_status"],
                                         "adapters_waiting": ["end_adapter", "mid_stack_tie"], "items": items}
    for vid, v in ip["panel_vendors"].items():
        doc["panel_vendors"][vid] = {"name": v["name"], "vendor_document": v["vendor_document"], "how_to_obtain": v["how_to_obtain"],
                                     "pattern_status": v["pattern_status"], "adapters_waiting": ["panel_bracket"],
                                     "items": [{"key": c["key"], "item": c["item"]} for c in common["panel"]]}
    for uid, u in load("unit_patterns")["patterns"].items():
        doc["units"][uid] = {"name": u["name"], "family": u["family"], "adapters_waiting": ["unit_tray"],
                             "items": [{"key": f"item_{i + 1}", "item": n["item"], "vendor_document": n.get("vendor_document"),
                                        "how_to_obtain": n.get("how_to_obtain")} for i, n in enumerate(u.get("needs_upload", []))]}
    return doc


def upload_list_markdown(lang: str = "en") -> str:
    doc = upload_list()
    lines = [f"# {t('upload.title', lang)}", "", t("status.notice", lang), "", t("upload.intro", lang), ""]
    for section, key in (("structure_vendors", "upload.structures"), ("panel_vendors", "upload.panels"), ("units", "upload.units")):
        lines += [f"## {t(key, lang)}", ""]
        for vid, v in doc[section].items():
            lines += [f"### {text(v['name'], lang)} (`{vid}`)", ""]
            if v.get("known"):
                lines += [f"{t('upload.known', lang)} {text(v['known'], lang)}", ""]
            if v.get("vendor_document"):
                lines += [f"{t('upload.document', lang)} {v['vendor_document']} ({t('upload.how.' + v['how_to_obtain'], lang)}).", ""]
            lines += [f"{t('upload.waiting', lang)} {', '.join(t('kind.' + k, lang) for k in v['adapters_waiting'])}.", ""]
            for it in v["items"]:
                extra = ""
                if it.get("vendor_document"):
                    extra = f" ({it['vendor_document']}; {t('upload.how.' + (it.get('how_to_obtain') or 'unknown'), lang)})"
                lines.append(f"- {text(it['item'], lang)}{extra}")
            lines.append("")
    lines += [t("legal.notice", lang), ""]
    return "\n".join(lines)


def write_upload_list(folder: Path | None = None) -> list[Path]:
    root = repo_root()
    folder = folder or root / "hardware" / "mechanical"
    out = [root / "data" / "mech" / "upload_list.yaml"]
    out[0].write_text("# GENERATED by `python -m gencube.mech records`. Vendor dimensions needed per structure and panel vendor.\n"
                      + yaml.safe_dump(upload_list(), sort_keys=False, allow_unicode=True, width=140), encoding="utf-8")
    for lang in LANGS:
        path = folder / ("UPLOAD_LIST.md" if lang == "en" else f"UPLOAD_LIST.{lang}.md")
        path.write_text(upload_list_markdown(lang), encoding="utf-8")
        out.append(path)
    return out
