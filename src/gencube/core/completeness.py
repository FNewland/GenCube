"""Completeness reporting and the upload mechanism.

A part record states, per data group, whether the data is complete, partial or
missing, and which vendor document holds what is missing. Users add the data to
the private store with a template (``template_for`` / ``import_overlay``) or attach
the document itself (``PrivateStore.attach``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .errors import DataError
from .i18n import has, t
from .io import read_yaml, to_yaml
from .part import UploadItem
from .store import Catalogue
from .values import local
from .vocab import DataGroup, GroupState

#: Sections of a part record that hold each data group.
GROUP_SECTIONS: dict[DataGroup, tuple[str, ...]] = {
    DataGroup.pins: ("stack", "connectors", "ports"),
    DataGroup.electrical_limits: ("power", "buses"),
    DataGroup.grounding: ("grounding",),
    DataGroup.command_set: ("protocol",),
    DataGroup.mechanical_drawing: ("mechanical",),
    DataGroup.thermal_limits: ("thermal",),
    DataGroup.inhibits: ("inhibits",),
}

#: Groups a stack check needs before its result can be called complete.
STACK_CHECK_GROUPS = (DataGroup.pins, DataGroup.electrical_limits, DataGroup.grounding)


@dataclass
class GroupReport:
    group: DataGroup
    status: GroupState
    held_in: str  # public | private | none
    needs_upload: list[UploadItem] = field(default_factory=list)


@dataclass
class PartStatus:
    part: str
    label: str
    groups: list[GroupReport]
    documents: list[dict[str, Any]] = field(default_factory=list)

    @property
    def complete(self) -> bool:
        return all(g.status in (GroupState.complete, GroupState.not_applicable) for g in self.groups)

    def group(self, group: DataGroup) -> GroupReport:
        return next(g for g in self.groups if g.group == group)


@dataclass
class UploadNeed:
    part: str
    group: DataGroup
    status: GroupState
    item: str
    vendor_document: str | None
    how_to_obtain: str
    note: object = None  # LocalText


@dataclass
class DesignCompleteness:
    """Whether a design rests on missing data, and what to upload if it does."""

    complete: bool
    uploads: list[UploadNeed]
    parts: list[PartStatus]


def part_status(cat: Catalogue, part_id: str) -> PartStatus:
    loaded = cat.load("part", part_id)
    part = loaded.model
    groups = []
    for group in DataGroup:
        gs = part.completeness.group(group)
        if any(loaded.is_private(section) for section in GROUP_SECTIONS[group]):
            held = "private"
        elif gs.status in (GroupState.missing, GroupState.not_applicable):
            held = "none"
        else:
            held = "public"
        groups.append(GroupReport(group, gs.status, held, list(gs.needs_upload)))
    docs = cat.private.documents(part.id) if cat.private else []
    label = f"{part.identity.vendor} {part.identity.model}"
    return PartStatus(part.id, label, groups, docs)


def design_completeness(cat: Catalogue, part_ids: list[str], groups: tuple[DataGroup, ...] | None = None) -> DesignCompleteness:
    """Report whether the listed parts have all the data a design needs.

    ``groups`` limits the check to some data groups (all groups when None). A design
    is incomplete as soon as one needed group of one part is partial or missing.
    """
    wanted = tuple(groups) if groups else tuple(DataGroup)
    statuses, uploads = [], []
    for part_id in dict.fromkeys(part_ids):
        status = part_status(cat, part_id)
        statuses.append(status)
        for g in status.groups:
            if g.group not in wanted or g.status in (GroupState.complete, GroupState.not_applicable):
                continue
            items = g.needs_upload or [UploadItem(item=f"group.{g.group}")]
            for item in items:
                uploads.append(
                    UploadNeed(status.part, g.group, g.status, item.item, item.vendor_document, str(item.how_to_obtain), item.note)
                )
    return DesignCompleteness(not uploads, uploads, statuses)


def item_text(item: str, lang: str) -> str:
    """Text of an upload item: the catalogue entry when the item is a known key, else the item as written."""
    key = f"upload.item.{item}"
    return t(key, lang) if has(key, lang) else item


def format_upload(need: UploadNeed | UploadItem, lang: str) -> str:
    doc = need.vendor_document or t("upload.document_unknown", lang)
    line = t("upload.line", lang, item=item_text(need.item, lang), document=doc, how=t(f"upload.how.{need.how_to_obtain}", lang))
    note = local(need.note, lang)
    return f"{line} ({note})" if note else line


def format_status(status: PartStatus, lang: str = "en") -> str:
    lines = [t("status.part_header", lang, part=status.part, label=status.label)]
    for g in status.groups:
        held = t(f"status.held.{g.held_in}", lang)
        lines.append(
            "  " + t("status.group_line", lang, group=t(f"group.{g.group}", lang), status=t(f"state.{g.status}", lang), held=held)
        )
        for item in g.needs_upload:
            lines.append("      - " + format_upload(item, lang))
    if status.documents:
        lines.append("  " + t("status.documents", lang))
        for doc in status.documents:
            lines.append(f"      - {doc['title']} ({doc['file']}, sha256 {doc['sha256'][:12]})")
    lines.append("  " + t("status.complete" if status.complete else "status.incomplete", lang))
    return "\n".join(lines)


def format_design(report: DesignCompleteness, lang: str = "en") -> str:
    if report.complete:
        return t("design.complete", lang)
    lines = [t("design.incomplete", lang, count=len(report.uploads))]
    for need in report.uploads:
        lines.append("  - " + t("design.line", lang, part=need.part, group=t(f"group.{need.group}", lang), upload=format_upload(need, lang)))
    return "\n".join(lines)


# -- template and import ------------------------------------------------------

#: Empty sections per data group. A template holds no made-up value: an untouched template imports nothing.
_SKELETONS: dict[DataGroup, dict[str, Any]] = {
    DataGroup.pins: {"stack": {"type": "", "part_number": "", "pins": {}}, "connectors": {}},
    DataGroup.electrical_limits: {"power": {"supplies": [], "outputs": [], "loads": {}}, "buses": []},
    DataGroup.grounding: {"grounding": {"grounding_class": "", "mounting_holes": {"tie": "", "resistance_ohm": None, "capacitance_nf": None}}},
    DataGroup.command_set: {"protocol": ""},
    DataGroup.mechanical_drawing: {
        "mechanical": {"size_mm": [None, None, None], "hole_pattern": "", "mass": None, "height_above_mm": None, "height_below_mm": None, "drawing": ""}
    },
    DataGroup.thermal_limits: {"thermal": {"operating": [None, None], "survival": [None, None], "dissipation": {}, "thermal_class": ""}},
    DataGroup.inhibits: {"inhibits": []},
}

#: Entry shapes shown as comments at the end of a template (keys and words are the schema's, so they stay English).
_EXAMPLES: dict[DataGroup, list[str]] = {
    DataGroup.pins: [
        "stack: {type: PC104-H1H2, pins: {H1-41: {function: I2C_A_SDA, vendor_name: SDA, direction: bidir, fitting: fixed}}}",
        "connectors: {J1: {function: debug, type: 4-pin header, pins: {'1': {function: GND, vendor_name: GND}}}}",
    ],
    DataGroup.electrical_limits: [
        "power: {supplies: [{name: VIN, rail: VBAT, voltage: [6.0, 8.4], current_max: 1.2}], loads: {idle: 0.2, peak: 1.5}}",
        "power: {outputs: [{name: OUT1, voltage: [4.9, 5.1], current_limit: 2.0, switched: true}]}",
        "buses: [{type: i2c, instance: A, connector: stack, address: 0x20, pullups: fitted}]",
        "buses: [{type: can, instance: A, connector: stack, node_id: 5, termination: not_fitted}]",
    ],
    DataGroup.grounding: ["grounding: {grounding_class: rc_tied, mounting_holes: {tie: '1 Mohm in parallel with 10 nF', resistance_ohm: 1000000}}"],
    DataGroup.command_set: ["protocol: vendor.unit-protocol-id"],
    DataGroup.mechanical_drawing: ["mechanical: {size_mm: [90.2, 95.9, 12.0], hole_pattern: pc104, mass: 85, height_above_mm: 7.0}"],
    DataGroup.thermal_limits: ["thermal: {operating: [-40, 85], survival: [-50, 100], dissipation: {idle: 0.2}, thermal_class: T0}"],
    DataGroup.inhibits: ["inhibits: [{kind: rbf, wiring: 'opens the battery positive line', connector: J3, pins: ['1', '2']}]"],
}


def template_for(cat: Catalogue, part_id: str, lang: str = "en") -> str:
    """Return a fill-in YAML for the data groups of a part that are partial or missing."""
    status = part_status(cat, part_id)
    todo = [g for g in status.groups if g.status in (GroupState.missing, GroupState.partial)]
    documents = [i.vendor_document for g in todo for i in g.needs_upload if i.vendor_document]
    body: dict[str, Any] = {
        "schema": "gencube.part/1",
        "id": status.part,
        "provenance": {"source": {"title": documents[0] if documents else "", "rev": "", "url": "", "page": ""}, "confidence": "confirmed"},
    }
    completeness: dict[str, Any] = {}
    for g in todo:
        body.update(_SKELETONS[g.group])
        completeness[str(g.group)] = {"status": str(g.status)}
    body["completeness"] = completeness
    head = [t("template.header", lang, part=status.part, label=status.label), ""]
    head += [t("template.how", lang), t("template.source", lang), t("template.confidence", lang), t("template.status", lang), t("template.delete", lang), ""]
    if todo:
        head.append(t("template.missing", lang))
        for g in todo:
            head.append("  " + t("template.group_line", lang, group=t(f"group.{g.group}", lang), status=t(f"state.{g.status}", lang)))
            head += [f"    - {format_upload(i, lang)}" for i in g.needs_upload]
    else:
        head.append(t("template.nothing", lang))
    tail = ["", t("template.examples", lang)] + [f"  {line}" for g in todo for line in _EXAMPLES[g.group]]
    comment = lambda lines: "".join(f"# {line}\n" if line else "#\n" for line in lines)  # noqa: E731
    return comment(head) + to_yaml(body) + comment(tail)


def _prune_empty(node: Any) -> Any:
    """Drop the empty placeholders a template leaves behind ('' and null and containers of them)."""
    if isinstance(node, dict):
        out = {k: _prune_empty(v) for k, v in node.items()}
        return {k: v for k, v in out.items() if v not in ("", None, {}, [])}
    if isinstance(node, list):
        out = [_prune_empty(v) for v in node]
        if out and all(v is None for v in out):
            return None
        return [v for v in out if v not in ("", {}, [])]
    return node


def import_overlay(cat: Catalogue, path: str | Path, source_title: str | None = None, source_rev: str | None = None, source_url: str | None = None) -> tuple[str, Path]:
    """Validate a filled-in template and store it in the private store. Returns the part id and the stored path.

    The file must name its source document, in ``provenance.source.title`` or by the
    ``source_title`` argument: a private value without a stated source is refused.
    """
    raw = read_yaml(path)
    if not isinstance(raw, dict) or raw.get("schema") != "gencube.part/1" or not raw.get("id"):
        raise DataError("error.import_not_part", path=str(path))
    raw = _prune_empty(raw)
    source = dict((raw.get("provenance") or {}).get("source") or {})
    for key, value in (("title", source_title), ("rev", source_rev), ("url", source_url)):
        if value:
            source[key] = value
    if not source.get("title"):
        raise DataError("error.import_no_source", path=str(path))
    confidence = (raw.get("provenance") or {}).get("confidence", "confirmed")
    part_id = raw["id"]
    overlay = {k: v for k, v in raw.items() if k not in ("schema", "id", "provenance")}
    if cat.public_path("part", part_id).is_file():
        # keep the public record's default provenance; put the user's source on each uploaded group
        _apply_source(overlay, source, confidence)
    else:
        overlay["provenance"] = {"source": source, "confidence": confidence}
    stored = cat.write_private_overlay("part", part_id, overlay)
    return part_id, stored


_PLAIN_NUMBERS = ("channels", "resistance_ohm", "capacitance_nf")
_RANGES = ("voltage", "operating", "survival")
_VECTORS = ("size_mm", "cog_mm")


def _apply_source(node: Any, source: dict[str, Any], confidence: str, key: str = "") -> None:
    """Put the stated source on every pin, value and range of an overlay that names none."""

    def mark(entry: dict[str, Any]) -> None:
        entry.setdefault("source", source)
        entry.setdefault("confidence", confidence)

    if isinstance(node, list):
        for item in node:
            if key == "inhibits" and isinstance(item, dict):
                mark(item)
            else:
                _apply_source(item, source, confidence, key)
        return
    if not isinstance(node, dict):
        return
    if key == "pins":
        for pin in node.values():
            if isinstance(pin, dict):
                mark(pin)
        return
    if key == "mounting_holes" or "value" in node or ("min" in node and "max" in node):
        mark(node)
        return
    for k, v in list(node.items()):
        if k in ("completeness", "options"):
            continue
        number = isinstance(v, (int, float)) and not isinstance(v, bool)
        if number and k not in _PLAIN_NUMBERS:
            node[k] = {"value": v, "source": source, "confidence": confidence}
        elif k in _RANGES and isinstance(v, list) and len(v) == 2:
            node[k] = {"min": v[0], "max": v[1], "source": source, "confidence": confidence}
        elif k in _VECTORS and isinstance(v, list):
            node[k] = {"value": v, "source": source, "confidence": confidence}
        else:
            _apply_source(v, source, confidence, k)
