"""Fill every filing from a mission file and an organisation profile.

For each filing the pack writes a Markdown document per language and one YAML file of
field values. Each field has a status: ``filled``; ``missing`` with the path to complete;
``to_write`` for an item with no data path, which the team writes or signs; or
``not_applicable``. Nothing is submitted anywhere: the documents are drafts for the
authority to assess.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from gencube.core.io import write_yaml

from . import debris as debris_mod
from . import route as route_mod
from . import timeline as timeline_mod
from .context import Context
from .definitions import FieldDef, FilingDef, GroupDef, load_filings, load_pending, load_timelines
from .i18n import LANGS, notice, t

VALUES_SCHEMA = "gencube.filing_values/1"
STATUSES = ("filled", "missing", "to_write", "not_applicable")


@dataclass
class FieldResult:
    group: GroupDef
    definition: FieldDef
    status: str
    value: Any = None
    complete_at: list[str] = field(default_factory=list)
    source: dict = field(default_factory=dict)
    undecided: bool = False  # the condition that makes the field apply could not be decided

    @property
    def key(self) -> str:
        return f"{self.group.id}.{self.definition.id}"


@dataclass
class FilingResult:
    definition: FilingDef
    applies: bool | None
    variant: str
    fields: list[FieldResult]

    def counts(self) -> dict[str, int]:
        out = {s: 0 for s in STATUSES}
        for f in self.fields:
            out[f.status] += 1
        return out

    def missing_paths(self) -> list[str]:
        seen: list[str] = []
        for f in self.fields:
            for p in f.complete_at:
                if p not in seen:
                    seen.append(p)
        return seen


def _field_value(ctx: Context, fdef: FieldDef, lang: str) -> tuple[str, Any, list[str]]:
    items = ctx.resolve(fdef.from_, lang)
    labelled = "[]" in fdef.from_
    missing = [it.path for it in items if not it.filled]
    if labelled:
        value: Any = {(it.label or str(n)): it.value for n, it in enumerate(items)} if any(it.label for it in items) else None
    else:
        value = items[0].value if items[0].filled else None
    return ("missing" if missing else "filled"), value, missing


def evaluate(ctx: Context, filing: FilingDef, lang: str | None = None) -> FilingResult:
    lang = lang or ctx.lang
    applies = ctx.flag(filing.applies.when)
    results: list[FieldResult] = []
    for group, fdef in filing.all_fields():
        source = filing.field_source(group, fdef)
        variant = fdef.variant or group.variant
        cond = ctx.flag(fdef.when) if fdef.when else True
        if applies is False or (variant and variant != ctx.variant) or cond is False:
            results.append(FieldResult(group, fdef, "not_applicable", source=source))
        elif fdef.from_ is None:
            results.append(FieldResult(group, fdef, "to_write", source=source, undecided=cond is None))
        else:
            status, value, missing = _field_value(ctx, fdef, lang)
            results.append(FieldResult(group, fdef, status, value, missing, source, undecided=cond is None))
    return FilingResult(filing, applies, ctx.variant if filing.variants else "standard", results)


# ---- rendering -----------------------------------------------------------------

def _show(value: Any, lang: str) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return t("pack.word_yes" if value else "pack.word_no", lang)
    if isinstance(value, dict):
        return "; ".join(f"{k}: {_show(v, lang) or t('pack.blank', lang)}" for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return "; ".join(_show(v, lang) for v in value)
    if isinstance(value, float):
        return f"{value:g}"
    return str(value).replace("\n", " ").replace("|", "/")


def values_document(ctx: Context, result: FilingResult) -> dict:
    """The YAML of field values of one filing; labels in both languages, values in the context language."""
    filing = result.definition
    fields: dict[str, dict] = {}
    for f in result.fields:
        entry: dict[str, Any] = {
            "label": dict(f.definition.label), "status": f.status, "type": f.definition.type, "scope": f.definition.scope,
            "from": f.definition.from_, "source": {k: v for k, v in f.source.items() if v},
        }
        if f.status in ("filled", "missing") and f.value is not None:
            entry["value"] = f.value
        if f.complete_at:
            entry["complete_at"] = f.complete_at
        if f.definition.optional:
            entry["optional"] = True
        if f.undecided:
            entry["applicability"] = "undecided"
        if f.definition.from_ and f.definition.from_.startswith("computed."):
            entry["origin"] = "computed"
        if f.definition.spectrum:
            entry["spectrum"] = f.definition.spectrum
        fields[f.key] = entry
    return {
        "schema": VALUES_SCHEMA,
        "filing": filing.id,
        "title": dict(filing.title),
        "mission": ctx.mission.get("id"),
        "organisation": (ctx.organisation or {}).get("id"),
        "generated": ctx.today.isoformat(),
        "notice": {lang: notice(lang) for lang in LANGS},
        "applies": {True: "yes", False: "no", None: "undecided"}[result.applies],
        "variant": result.variant,
        "summary": result.counts(),
        "fields": fields,
    }


def filing_markdown(ctx: Context, result: FilingResult, lang: str, root=None) -> str:
    filing = result.definition
    src = filing.provenance.source
    counts = result.counts()
    lines = [f"# {filing.title[lang]}", "", f"> {notice(lang)}", "",
             f"- **{t('pack.mission', lang)}** {ctx.mission.get('identity', {}).get('name')} (`{ctx.mission.get('id')}`)",
             f"- **{t('pack.authority', lang)}** {filing.authority[lang]}",
             f"- **{t('pack.applies', lang)}** {t('pack.applies_' + {True: 'yes', False: 'no', None: 'undecided'}[result.applies], lang)}" + (f" {filing.applies.note[lang]}" if filing.applies.note else ""),
             f"- **{t('pack.submission', lang)}** {filing.submission[lang]}",
             f"- **{t('pack.source', lang)}** {src.title}" + (f", {src.rev}" if src.rev else "") + (f" ({src.url})" if src.url else "") + f". {t('pack.confidence', lang)} {t('confidence.' + filing.provenance.confidence, lang)}." + (f" {src.note}" if src.note else ""),
             f"- **{t('pack.generated', lang)}** {ctx.today.isoformat()}",
             f"- **{t('pack.counts', lang)}** " + ", ".join(f"{t('pack.status.' + s, lang)} {counts[s]}" for s in STATUSES), ""]
    if filing.variants:
        variant = filing.variants[result.variant]
        lines += [f"## {t('pack.variant', lang)}: {variant.title[lang]}", ""] + [f"- {r[lang]}" for r in variant.rules]
        if variant.open_point:
            lines.append(f"- **{t('pack.open_point', lang)}** {variant.open_point[lang]}")
        lines.append("")
    if result.applies is False:
        lines += [t("pack.not_needed", lang), ""]
        return "\n".join(lines)
    for group in filing.groups:
        rows = [f for f in result.fields if f.group is group]
        lines += [f"## {group.title[lang]}", "",
                  f"| {t('pack.col.field', lang)} | {t('pack.col.value', lang)} | {t('pack.col.status', lang)} | {t('pack.col.complete', lang)} | {t('pack.col.scope', lang)} | {t('pack.col.source', lang)} |", "|---|---|---|---|---|---|"]
        for f in rows:
            label = f.definition.label[lang] + (f" ({t('pack.optional', lang)})" if f.definition.optional else "")
            if f.definition.note:
                label += f" *{f.definition.note[lang]}*"
            status = t("pack.status." + f.status, lang) + (f" ({t('pack.undecided', lang)})" if f.undecided else "")
            where = ", ".join(f"`{p}`" for p in f.complete_at) if f.complete_at else (t("pack.team", lang) if f.status == "to_write" else "")
            clause = "; ".join(x for x in (f.source.get("clause"), t("confidence." + f.source["confidence"], lang)) if x)
            lines.append(f"| {label} | {_show(f.value, lang)} | {status} | {where} | {t('pack.scope.' + f.definition.scope, lang)} | {clause} |")
        lines.append("")
    to_write = [f for f in result.fields if f.status == "to_write"]
    if to_write:
        lines += [f"## {t('pack.to_write_title', lang)}", "", t("pack.to_write_intro", lang), ""] + [f"- {f.definition.label[lang]}" for f in to_write] + [""]
    if filing.rules and filing.id == "debris-assessment":
        lines += [f"## {t('pack.rules', lang)}", "", t("pack.rules_see", lang), ""]
    if filing.process_rules:
        lines += [f"## {t('pack.process', lang)}", ""] + [f"- {r[lang]}" for r in filing.process_rules] + [""]
    if filing.open_points:
        lines += [f"## {t('pack.open_points', lang)}", ""] + [f"- {r[lang]}" for r in filing.open_points] + [""]
    fees = [f for f in load_timelines(root)["fees"] if f["filing"] == filing.id]
    if fees:
        lines += [f"## {t('pack.fees', lang)}", "", t("pack.fees_intro", lang), ""]
        for fee in fees:
            amount = t("pack.fee_none", lang) if fee["amount"] is None else f"{fee['amount']:,.2f} {fee['currency']}"
            when = fee.get("fee_year") or fee.get("as_of") or ""
            lines.append(f"- {amount}: {fee['basis'][lang]}" + (f" ({when})" if when else "") + f". {t('pack.confidence', lang)} {t('confidence.' + fee['confidence'], lang)}." + (f" {fee['note'][lang]}" if fee.get("note") else ""))
        lines.append("")
    pending = [p for p in load_pending(root)["items"] if filing.id in p["affects"]]
    if pending:
        lines += [f"## {t('pack.pending', lang)}", "", t("pack.pending_intro", lang), ""] + [f"- **{p['title'][lang]}** {p['stage'][lang]} {p['effect'][lang]}" for p in pending] + [""]
    if filing.contacts:
        lines += [f"## {t('pack.contacts', lang)}", ""] + [f"- {c.purpose[lang]}: {c.email}" for c in filing.contacts] + [""]
    return "\n".join(lines)


def index_markdown(ctx: Context, results: list[FilingResult], rec, timeline, debris_report, lang: str, root=None) -> str:
    lines = [f"# {t('pack.index_title', lang, mission=ctx.mission.get('identity', {}).get('name'))}", "", f"> {notice(lang)}", "",
             t("pack.index_intro", lang), ""]
    if ctx.organisation is None:
        lines += [f"**{t('pack.no_organisation', lang, id=ctx.mission.get('organisation') or '-')}**", ""]
    elif ctx.organisation.get("synthetic"):
        lines += [f"**{t('pack.synthetic_organisation', lang)}**", ""]
    lines += [f"## {t('pack.order', lang)}", "",
              f"| # | {t('pack.col.filing', lang)} | {t('pack.applies', lang)} | " + " | ".join(t('pack.status.' + s, lang) for s in STATUSES) + " |", "|---|---|---|" + "---|" * len(STATUSES)]
    for n, r in enumerate(results, 1):
        c = r.counts()
        name = f"[{r.definition.title[lang]}]({n:02d}-{r.definition.id}.md)"
        lines.append(f"| {n} | {name} | {t('pack.applies_' + {True: 'yes', False: 'no', None: 'undecided'}[r.applies], lang)} | " + " | ".join(str(c[s]) for s in STATUSES) + " |")
    lines += ["", t("pack.order_note", lang), "",
              f"## {t('route.title', lang)}", "",
              (t("route.recommended", lang, route=rec.route_data[rec.recommended]["title"][lang], category=t(f"route.category.{rec.ised_category}", lang)) if rec.recommended else t("route.no_recommendation", lang)),
              "", f"**{t('route.open_point', lang)}** {rec.open_point[lang]}", "", t("pack.see", lang, file="route.md"), "",
              f"## {t('timeline.title', lang)}", ""]
    if timeline is None:
        lines += [t("timeline.no_date", lang), ""]
    else:
        lines += [t("timeline.ok" if timeline.can_be_met else "timeline.cannot", lang), "", t("pack.see", lang, file="timeline.md"), ""]
    lines += [f"## {t('debris.title', lang)}", "", f"{t('debris.overall', lang)} {t('debris.state.' + debris_report.state, lang)}", "", t("pack.see", lang, file="debris-check.md"), "",
              f"## {t('pack.to_complete', lang)}", ""]
    paths: list[str] = []
    for r in results:
        if r.applies is not False:
            for p in r.missing_paths():
                if p not in paths:
                    paths.append(p)
    lines += [f"- `{p}`" for p in paths] or [t("pack.nothing_missing", lang)]
    lines += ["", f"## {t('pack.pending', lang)}", "", t("pack.pending_intro", lang), ""]
    lines += [f"- **{p['title'][lang]}** {p['stage'][lang]}" for p in load_pending(root)["items"]] + [""]
    return "\n".join(lines)


@dataclass
class Pack:
    context: Context
    results: list[FilingResult]
    route: Any
    timeline: Any
    debris: Any
    written: list[Path] = field(default_factory=list)


def build_pack(ctx: Context, root: str | Path | None = None, launch_date: str | None = None) -> Pack:
    filings = load_filings(root)
    results = [evaluate(ctx, f) for f in filings.values()]
    return Pack(ctx, results, route_mod.recommend(ctx, root=root), timeline_mod.build(ctx, launch_date, root=root), debris_mod.check(ctx, root=root))


def write_pack(pack: Pack, out: str | Path, langs: tuple[str, ...] = LANGS, root: str | Path | None = None) -> list[Path]:
    """Write ``<out>/<lang>/NN-<filing>.md`` and ``<out>/values/NN-<filing>.yaml``, with the route, timeline and debris check."""
    out = Path(out)
    ctx = pack.context
    written: list[Path] = []
    filings = load_filings(root)
    (out / "values").mkdir(parents=True, exist_ok=True)
    for n, result in enumerate(pack.results, 1):
        path = out / "values" / f"{n:02d}-{result.definition.id}.yaml"
        write_yaml(path, values_document(ctx, result), header=notice("en") + "\n" + notice("fr"))
        written.append(path)
    extra = {"route": {lang: pack.route.as_dict(lang) for lang in langs}, "debris-check": {lang: pack.debris.as_dict(lang) for lang in langs}}
    if pack.timeline is not None:
        extra["timeline"] = {lang: pack.timeline.as_dict(lang) for lang in langs}
    for name, doc in extra.items():
        path = out / "values" / f"{name}.yaml"
        write_yaml(path, {"schema": "gencube.regulatory_report/1", "report": name, **doc}, header=notice("en") + "\n" + notice("fr"))
        written.append(path)
    for lang in langs:
        folder = out / lang
        folder.mkdir(parents=True, exist_ok=True)
        for n, result in enumerate(pack.results, 1):
            # values are resolved again in the document language so that bilingual texts come out in it
            localised = evaluate(ctx, filings[result.definition.id], lang)
            path = folder / f"{n:02d}-{result.definition.id}.md"
            path.write_text(filing_markdown(ctx, localised, lang, root), encoding="utf-8")
            written.append(path)
        docs = {"index.md": index_markdown(ctx, pack.results, pack.route, pack.timeline, pack.debris, lang, root),
                "route.md": pack.route.to_markdown(lang), "debris-check.md": pack.debris.to_markdown(lang)}
        if pack.timeline is not None:
            docs["timeline.md"] = pack.timeline.to_markdown(lang)
        for name, text in docs.items():
            path = folder / name
            path.write_text(text, encoding="utf-8")
            written.append(path)
    pack.written = written
    return written
