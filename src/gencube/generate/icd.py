"""Electrical interface control document and harness list by port class."""

from __future__ import annotations

from gencube.analysis.design import ResolvedDesign
from gencube.core import Catalogue

from .render import Doc, Join, Loc, Num, T, Upload, conf


def _profile(design: ResolvedDesign, cat: Catalogue):
    try:
        return cat.profile(design.profile)
    except Exception:
        return None


def electrical_icd(design: ResolvedDesign, cat: Catalogue | None = None) -> Doc:
    cat = cat or Catalogue(use_private=False)
    doc = Doc("electrical_icd", T("icd.title"), design=design)
    profile = _profile(design, cat)
    doc.p("icd.intro", profile=design.profile)
    doc.data["profile"] = design.profile
    # backbone
    doc.h("icd.backbone_heading")
    pins = []
    if profile is not None:
        for pin, assignment in profile.pins.items():
            pins.append({"pin": pin, "function": str(assignment.function), "note": assignment.note})
        doc.table(["col.pin", "col.function", "col.note"], [[p["pin"], p["function"], p["note"] or ""] for p in pins])
        doc.p("icd.backbone_rule")
        rails = []
        electrical = getattr(profile, "electrical", None)
        for name, rng in (getattr(electrical, "rails", None) or {}).items():
            rails.append({"rail": str(name), "min_v": rng.min, "max_v": rng.max, "confidence": str(rng.confidence or profile.provenance.confidence or "unknown"), "note": rng.note})
        if rails:
            doc.table(["col.rail", "col.min_v", "col.max_v", "col.confidence", "col.note"],
                      [[r["rail"], Num(r["min_v"], 3), Num(r["max_v"], 3), conf(r["confidence"]), r["note"] or ""] for r in rails])
        doc.p("icd.pin_current", current=Num(design.pin_current_a.value, 1), confidence=conf(design.pin_current_a.confidence))
        doc.data["rails"] = rails
        link_signals = getattr(profile, "link_signals", None)
        if link_signals:
            doc.h("icd.link_heading", 3)
            doc.items([Join([str(s.function), Loc(s.description)], sep=": ") for s in link_signals])
            doc.data["link_signals"] = [str(s.function) for s in link_signals]
    else:
        doc.p("icd.no_profile", profile=design.profile)
    doc.data["backbone_pins"] = pins
    # units
    doc.h("icd.units_heading")
    rows, units = [], []
    for p in design.parts:
        if p.kind == "extra" and not p.ports:
            continue
        where = T("icd.where_stack", stack=p.stack, position=p.position if p.position is not None else "?") if p.stack else (p.slot or T("common.unknown"))
        state = T("icd.data_incomplete", n=len(p.missing)) if p.missing else (T("icd.data_custom") if p.part_id is None else T("icd.data_complete"))
        ports = list(p.ports) or (["P7"] if p.stack else [])
        rows.append([p.designator, Loc(p.name), where, ", ".join(ports) or T("common.unknown"), state])
        units.append({"designator": p.designator, "part": p.part_id, "stack": p.stack, "position": p.position, "slot": p.slot,
                      "port_classes": ports, "missing": p.missing})
    doc.table(["col.designator", "col.item", "col.location", "col.port_classes", "col.data_state"], rows)
    doc.data["units"] = units
    missing = [(p.designator, m) for p in design.parts for m in p.missing if m.split(":")[0] in ("pins", "electrical_limits", "grounding", "inhibits")]
    if missing:
        doc.h("icd.missing_heading")
        doc.p("icd.missing_intro")
        doc.items([Upload(d, m) for d, m in missing])
    doc.data["incomplete"] = bool(missing)
    doc.data["uploads_needed"] = [{"designator": d, "item": m} for d, m in missing]
    # modes and loads per rail are not known per rail: state it
    doc.h("icd.rules_heading")
    doc.items([T("icd.rule_inhibit"), T("icd.rule_adapter"), T("icd.rule_open"), T("icd.rule_bus")])
    return doc


def harness_list(design: ResolvedDesign, cat: Catalogue | None = None) -> Doc:
    cat = cat or Catalogue(use_private=False)
    doc = Doc("harness_list", T("harness.title"), design=design)
    try:
        classes = cat.port_classes().classes
    except Exception:
        classes = {}
    doc.p("harness.intro")
    by_class: dict[str, list[dict]] = {}
    for h in design.harness:
        by_class.setdefault(h.get("port_class") or ("coax" if h.get("basis") == "coax" else "none"), []).append(h)
    doc.data["harness"] = []
    known = {p.designator for p in design.parts}
    for port_class in sorted(by_class, key=lambda c: (c == "none", len(c), c)):
        entries = by_class[port_class]
        definition = classes.get(port_class) if port_class not in ("none", "coax") else None
        if definition is None and port_class != "coax":
            definition = next((v for k, v in classes.items() if str(k) == port_class), None)
        if definition is not None:
            doc.blocks.append(("h", 2, Join([port_class, Loc(definition.name)], sep=": ")))
            doc.text(Loc(definition.definition))
            doc.text(Join([T("harness.platform_port"), Loc(definition.platform_port)], sep=" "))
            signals = [str(s) for s in definition.signals]
        elif port_class == "none":
            doc.h("harness.no_class_heading")
            doc.p("harness.no_class_note")
            signals = []
        elif port_class == "coax":
            doc.h("harness.coax_heading")
            doc.p("harness.coax_note")
            signals = []
        else:
            doc.blocks.append(("h", 2, T("harness.unknown_class", cls=port_class)))
            signals = []
        rows = []
        for h in entries:
            ends_known = all(end.split(".")[0] in known for end in (h["from"], h["to"]))
            note = h.get("note")
            rows.append([h["id"], h["from"], h["to"], ", ".join(signals) or T("harness.signals_per_note"), Loc(note) if isinstance(note, dict) else (note or ""),
                         T("common.is_yes") if ends_known else T("harness.end_unknown")])
            doc.data["harness"].append({"id": h["id"], "from": h["from"], "to": h["to"], "port_class": None if port_class in ("none", "coax") else port_class,
                                        "signals": signals, "note": h.get("note"), "ends_resolved": ends_known})
        doc.table(["col.harness_id", "col.from", "col.to", "col.signals", "col.note", "col.ends_known"], rows)
    if not design.harness:
        doc.p("harness.none")
    # payload ports with no harness entry
    used = {h.get("port_class") for h in design.harness if "payload" in (h["from"], h["to"])}
    open_ports = [p for p in design.payload_ports if p not in used and p != "P7"]
    if open_ports:
        doc.p("harness.payload_open", ports=", ".join(open_ports))
    doc.data["payload_ports_without_harness"] = open_ports
    doc.items([T("icd.rule_inhibit"), T("harness.rule_lengths")])
    return doc
