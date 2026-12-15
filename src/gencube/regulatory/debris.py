"""Check a mission against each rule of ISED Decision SMSE-009-26.

Lifetime, reliability and collision figures are inputs supplied by the design analysis
(stream B computes them). This module compares them with the limits recorded in
``data/regulatory/filings/debris-assessment.yaml`` and says which inputs are absent.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .definitions import Rule, load_filings
from .i18n import notice, t

STATES = ("pass", "fail", "unknown", "not_applicable", "info")


@dataclass
class RuleResult:
    rule: Rule
    state: str
    value: object = None
    complete_at: list[str] | None = None
    detail_key: str | None = None
    detail_params: dict | None = None

    def detail(self, lang: str) -> str:
        if not self.detail_key:
            return ""
        return t(f"debris.detail.{self.detail_key}", lang, **(self.detail_params or {}))

    def as_dict(self, lang: str) -> dict:
        out = {"rule": self.rule.id, "state": self.state, "requirement": self.rule.text[lang]}
        if self.value is not None:
            out["value"] = self.value
        if self.rule.limit is not None:
            out["limit"] = self.rule.limit
            out["unit"] = self.rule.unit
        if self.complete_at:
            out["complete_at"] = self.complete_at
        if self.detail_key:
            out["detail"] = self.detail(lang)
        if self.rule.note:
            out["note"] = self.rule.note[lang]
        return out


@dataclass
class DebrisReport:
    results: list[RuleResult]
    open_points: list[dict]
    source: dict
    launch_date: str | None

    @property
    def state(self) -> str:
        states = {r.state for r in self.results}
        return "fail" if "fail" in states else "unknown" if "unknown" in states else "pass"

    def as_dict(self, lang: str) -> dict:
        return {
            "decision": self.source,
            "overall": self.state,
            "rules": [r.as_dict(lang) for r in self.results],
            "open_points": [p[lang] for p in self.open_points],
            "notice": notice(lang),
        }

    def to_markdown(self, lang: str) -> str:
        lines = [f"# {t('debris.title', lang)}", "", f"> {notice(lang)}", "", t("debris.intro", lang), "",
                 f"**{t('debris.overall', lang)}** {t(f'debris.state.{self.state}', lang)}", "",
                 f"| {t('debris.col.rule', lang)} | {t('debris.col.requirement', lang)} | {t('debris.col.value', lang)} | {t('debris.col.state', lang)} |", "|---|---|---|---|"]
        for r in self.results:
            value = "" if r.value is None else str(r.value)
            extra = r.detail(lang)
            if r.complete_at:
                extra = (extra + " " if extra else "") + t("debris.complete_at", lang, paths=", ".join(f"`{p}`" for p in r.complete_at))
            lines.append(f"| {r.rule.id} | {r.rule.text[lang]} | {value} | {t(f'debris.state.{r.state}', lang)}{'. ' + extra if extra else ''} |")
        lines += ["", f"## {t('debris.open_points', lang)}", ""] + [f"- {p[lang]}" for p in self.open_points] + [""]
        return "\n".join(lines)


def _val(ctx, path: str):
    items = ctx.resolve(path)
    item = items[0]
    return (item.value if item.filled else None), item.path


def check(ctx, root: str | Path | None = None) -> DebrisReport:
    filing = load_filings(root)["debris-assessment"]
    results: list[RuleResult] = []
    propulsion = ctx.inputs["platform"].get("propulsion")
    for rule in filing.rules:
        if rule.applies_when and ctx.flag(rule.applies_when) is False:
            results.append(RuleResult(rule, "not_applicable"))
            continue
        kind = rule.kind
        if kind == "info":
            results.append(RuleResult(rule, "info"))
        elif kind in ("min", "max", "max_exclusive"):
            value, path = _val(ctx, rule.input)
            if value is None:
                results.append(RuleResult(rule, "unknown", complete_at=[path]))
                continue
            value = float(value)
            ok = value >= rule.limit if kind == "min" else value <= rule.limit if kind == "max" else value < rule.limit
            detail = None
            if ok and kind == "min" and value == rule.limit:
                detail = "meets_exactly"
            if ok and rule.encouraged is not None and value < rule.encouraged:
                detail = "below_encouraged"
            params: dict = {"encouraged": rule.encouraged}
            if rule.input == "computed.debris.post_mission_lifetime_years":
                # say where the figure comes from: computed by the analysis, or declared (typed in), never left implicit
                d = ctx.computed["debris"]
                detail = "lifetime_inconsistent" if d.get("inconsistent") else f"lifetime_{d['basis']}"
                orbital = d["orbital_lifetime_years"]
                params = {"orbital": orbital if isinstance(orbital, (int, float)) else "-", "life": d["operational_life_years"] if d["operational_life_years"] is not None else "-",
                          "declared": d["declared_post_mission_years"] if d["declared_post_mission_years"] is not None else "-",
                          "case": (d["analysis"] or {}).get("case") or "-"}
            results.append(RuleResult(rule, "pass" if ok else "fail", value=value, detail_key=detail, detail_params=params))
        elif kind == "propulsion_above":
            apogee, path = _val(ctx, rule.input)
            if apogee is None:
                results.append(RuleResult(rule, "unknown", complete_at=[path]))
            elif float(apogee) <= rule.limit:
                results.append(RuleResult(rule, "not_applicable", value=apogee, detail_key="apogee_at_or_below", detail_params={"limit": rule.limit}))
            elif propulsion is None:
                results.append(RuleResult(rule, "unknown", value=apogee, complete_at=[rule.requires]))
            else:
                results.append(RuleResult(rule, "pass" if propulsion else "fail", value=apogee, detail_key="propulsion_yes" if propulsion else "propulsion_no"))
        elif kind == "declared_if":
            condition, cpath = _val(ctx, rule.condition)
            if condition is None:
                results.append(RuleResult(rule, "unknown", complete_at=[cpath]))
            elif not condition:
                results.append(RuleResult(rule, "not_applicable", detail_key="not_above_crewed"))
            else:
                value, path = _val(ctx, rule.input)
                results.append(RuleResult(rule, "pass", detail_key="described") if value else RuleResult(rule, "unknown", complete_at=[path]))
        elif kind == "present":
            paths = list(rule.inputs)
            if rule.also_if_no_propulsion and propulsion is False:
                paths.append(rule.also_if_no_propulsion)
            absent = []
            for p in paths:
                value, path = _val(ctx, p)
                if value is None:
                    absent.append(path)
            if absent:
                results.append(RuleResult(rule, "unknown", complete_at=absent))
            else:
                results.append(RuleResult(rule, "pass", detail_key="described"))
        elif kind == "effective_date":
            launch = ctx.mission.get("launch", {}).get("date")
            from .timeline import parse_date

            when = parse_date(launch) if launch else None
            start = parse_date(rule.conditions_from)
            if when is None:
                results.append(RuleResult(rule, "info", detail_key="launch_unknown"))
            else:
                results.append(RuleResult(rule, "info", value=when.isoformat(), detail_key="conditions_apply" if when >= start else "conditions_before"))
    return DebrisReport(results, filing.open_points, filing.provenance.source.model_dump(exclude_none=True), ctx.mission.get("launch", {}).get("date"))
