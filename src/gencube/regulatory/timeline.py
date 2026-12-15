"""Dependency chain and dates of the filings, worked back from the launch date.

The durations are the service standards and lead times of
``data/regulatory/fees_and_timelines.yaml`` and the launch provider's due dates (six and
two months before launch). A step whose latest start lies before today is flagged: the
schedule cannot be met as the published standards stand. Service standards are the
authorities' targets, so a date here is a planning aid.
"""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

from .definitions import load_filings, load_timelines
from .i18n import notice, t

DONE_STATES = {"submitted", "published", "granted"}


def parse_date(text: str | None) -> date | None:
    """Read YYYY-MM-DD, YYYY-MM, YYYY-Qn or YYYY. A month, quarter or year gives its first day, the earliest reading."""
    if not text:
        return None
    text = str(text).strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.fullmatch(r"(\d{4})-(\d{2})", text)
    if m:
        return date(int(m[1]), int(m[2]), 1)
    m = re.fullmatch(r"(\d{4})[- ]?Q([1-4])", text, re.I)
    if m:
        return date(int(m[1]), 3 * int(m[2]) - 2, 1)
    m = re.fullmatch(r"(\d{4})", text)
    if m:
        return date(int(m[1]), 1, 1)
    return None


def add_months(day: date, months: float) -> date:
    """Shift by calendar months; a half month counts as 15 days. Negative values go back."""
    whole = int(months) if months >= 0 else -int(-months)
    part = months - whole
    index = day.year * 12 + day.month - 1 + whole
    year, month = divmod(index, 12)
    month += 1
    shifted = date(year, month, min(day.day, calendar.monthrange(year, month)[1]))
    return shifted + timedelta(days=round(part * 30))


@dataclass
class Step:
    id: str
    filing: str | None
    label_key: str
    start_by: date | None
    needed_by: date | None
    duration_days: int | None
    basis_key: str
    basis_params: dict = field(default_factory=dict)
    depends_on: list[str] = field(default_factory=list)
    state: str = "ok"  # ok, late, done, unknown, info, passed
    kind: str = "filing"  # filing, milestone, rule
    days_short: int | None = None

    def as_dict(self, lang: str) -> dict:
        out = {"id": self.id, "what": t(f"timeline.step.{self.label_key}", lang), "state": self.state,
               "start_by": self.start_by.isoformat() if self.start_by else None,
               "needed_by": self.needed_by.isoformat() if self.needed_by else None,
               "duration_days": self.duration_days, "basis": t(f"timeline.basis.{self.basis_key}", lang, **self.basis_params)}
        if self.filing:
            out["filing"] = self.filing
        if self.depends_on:
            out["depends_on"] = self.depends_on
        if self.days_short:
            out["days_short"] = self.days_short
        return out


@dataclass
class Timeline:
    launch: date
    launch_text: str
    today: date
    steps: list[Step]
    assumptions: list[str]

    @property
    def late(self) -> list[Step]:
        return [s for s in self.steps if s.state == "late"]

    @property
    def can_be_met(self) -> bool:
        return not self.late

    def as_dict(self, lang: str) -> dict:
        return {
            "launch_date": self.launch.isoformat(), "launch_date_as_written": self.launch_text, "today": self.today.isoformat(),
            "can_be_met": self.can_be_met,
            "late_steps": [s.id for s in self.late],
            "steps": [s.as_dict(lang) for s in self.steps],
            "assumptions": [t(f"timeline.assumption.{a}", lang) for a in self.assumptions],
            "notice": notice(lang),
        }

    def to_markdown(self, lang: str) -> str:
        lines = [f"# {t('timeline.title', lang)}", "", f"> {notice(lang)}", "",
                 t("timeline.intro", lang, launch=self.launch.isoformat(), today=self.today.isoformat()), ""]
        if self.can_be_met:
            lines.append(f"**{t('timeline.ok', lang)}**")
        else:
            lines.append(f"**{t('timeline.cannot', lang)}**")
            for s in self.late:
                lines.append(f"- {t(f'timeline.step.{s.label_key}', lang)}: {t('timeline.late_by', lang, start=s.start_by.isoformat(), days=s.days_short)}")
        lines += ["", f"| {t('timeline.col.start', lang)} | {t('timeline.col.needed', lang)} | {t('timeline.col.what', lang)} | {t('timeline.col.days', lang)} | {t('timeline.col.state', lang)} | {t('timeline.col.basis', lang)} |", "|---|---|---|---|---|---|"]
        for s in sorted(self.steps, key=lambda s: (s.start_by or s.needed_by or date.max, s.needed_by or date.max)):
            lines.append("| {} | {} | {} | {} | {} | {} |".format(
                s.start_by.isoformat() if s.start_by else "", s.needed_by.isoformat() if s.needed_by else "",
                t(f"timeline.step.{s.label_key}", lang), s.duration_days if s.duration_days is not None else "",
                t(f"timeline.state.{s.state}", lang), t(f"timeline.basis.{s.basis_key}", lang, **s.basis_params)))
        lines += ["", f"## {t('timeline.assumptions', lang)}", ""] + [f"- {t(f'timeline.assumption.{a}', lang)}" for a in self.assumptions] + [""]
        return "\n".join(lines)


def build(ctx, launch_date: str | None = None, today: date | None = None, root: str | Path | None = None) -> Timeline | None:
    """Return the timeline, or None when no launch date can be read."""
    data = load_timelines(root)
    load_filings(root)
    text = launch_date or (ctx.mission.get("launch") or {}).get("date")
    launch = parse_date(text)
    if launch is None:
        return None
    today = today or ctx.today
    dur = data["durations"]
    rules = data["rules"]
    states = {k: (v or {}).get("status") for k, v in (ctx.inputs.get("filings") or {}).items()}
    baseline = (ctx.mission.get("launch") or {}).get("baseline")
    months_evidence = 3.5 if baseline == "iss_deployment" else 2
    evidence_due = add_months(launch, -months_evidence)
    steps: list[Step] = []
    assumptions = ["service_standards", "evidence_due_iss" if baseline == "iss_deployment" else "evidence_due"]

    def back(day: date, key: str) -> tuple[date | None, int | None]:
        days = dur[key]["days"]
        return (day - timedelta(days=days), days) if days is not None else (None, None)

    def add(step: Step, state_key: str | None = None) -> Step:
        if state_key and states.get(state_key) in DONE_STATES:
            step.state = "done"
        elif step.kind != "filing":
            step.state = "passed" if step.needed_by and step.needed_by < today and step.id != "registration" else "info"
        elif step.start_by is None:
            step.state = "unknown"
        elif step.start_by < today:
            step.state = "late"
            step.days_short = (today - step.start_by).days
        steps.append(step)
        return step

    remote = ctx.flag("remote_sensing")
    amateur = ctx.flag("amateur_bands")
    export = ctx.flag("export")

    # the licence evidence the launch provider asks for
    add(Step("launch-evidence", "launch-licence-evidence", "evidence", evidence_due, evidence_due, 0, "provider_evidence", {"months": months_evidence},
             depends_on=["ised-space-station", "itu-api"] + (["iaru"] if amateur else []) + (["rsssa"] if remote is not False else [])), "launch_licence_evidence")
    add(Step("provider-l-6", None, "provider_l6", None, add_months(launch, -6), None, "provider_l6", kind="milestone"))

    # the ISED licence must be granted before the evidence is due; with a remote sensing licence, before that application is complete
    ised_needed = evidence_due
    if remote is not False:
        rsssa_start, rsssa_days = back(evidence_due, "rsssa_licence")
        add(Step("rsssa", "rsssa-licence", "rsssa", rsssa_start, evidence_due, rsssa_days, "rsssa", depends_on=["ised-space-station", "itu-api"]), "rsssa_licence")
        add(Step("rsssa-launch-report", "rsssa-licence", "rsssa_launch_report", None, launch - timedelta(days=rules["rsssa_launch_report_days"]["value"]), None, "rsssa_launch_report", kind="milestone"))
        ised_needed = rsssa_start
        assumptions.append("rsssa_chain" if remote else "rsssa_unknown")
    ised_start, ised_days = back(ised_needed, "ised_space_station")
    add(Step("ised-space-station", "ised-space-station", "ised_space", ised_start, ised_needed, ised_days, "ised_space", depends_on=["debris", "itu-api"]), "ised_space_station")
    add(Step("debris", "debris-assessment", "debris", ised_start, ised_start, 0, "debris"), "debris_assessment")
    add(Step("ised-modification", "ised-space-station", "ised_modification", None, launch - timedelta(days=rules["ised_modification_days_before_launch"]["value"]), None, "ised_modification", kind="milestone"))

    # ITU: the API goes to ISED no later than the licence application, and no more than six months before it
    window = rules["ised_itu_window_months"]["value"]
    api = add(Step("itu-api", "itu-filing", "itu_api", ised_start, ised_start, 0, "itu_api", {"months": window, "earliest": add_months(ised_start, -window).isoformat()}), "itu_api")
    advisory = add_months(launch, -12 * rules["itu_api_preferably_years"]["value"])
    add(Step("itu-api-advisory", "itu-filing", "itu_api_advisory", None, advisory, None, "itu_api_advisory", kind="rule"))
    if advisory < today and api.state != "done":
        assumptions.append("api_advisory_missed")
    pub_days = dur["itu_api_publication"]["days"]
    add(Step("itu-api-publication", "itu-filing", "itu_api_publication", None, ised_start + timedelta(days=pub_days), pub_days, "itu_api_publication", kind="rule", depends_on=["itu-api"]))
    add(Step("itu-api-comments", "itu-filing", "itu_api_comments", None, ised_start + timedelta(days=pub_days + dur["itu_api_comments"]["days"]), dur["itu_api_comments"]["days"], "itu_api_comments", kind="rule", depends_on=["itu-api-publication"]))
    if ctx.flag("sdm"):
        add(Step("itu-sdm-notification", "itu-filing", "itu_sdm_notification", None, add_months(launch, rules["sdm_notification_months_after_launch"]["value"]), None, "itu_sdm_notification", kind="rule"))

    if amateur is not False:
        # the request follows the API; the IARU states no total time, so no latest start can be computed
        add(Step("iaru", "iaru-coordination", "iaru", None, evidence_due, None, "iaru", {"api": ised_start.isoformat()}, depends_on=["itu-api"]), "iaru_coordination")
        assumptions.append("iaru_unknown")

    if ctx.flag("canadian_station") is not False:
        es_start, es_days = back(launch, "ised_earth_station_licence")
        add(Step("ised-earth-station", "ised-earth-station", "earth_station", es_start, launch, es_days, "earth_station",
                 {"earliest": add_months(launch, -12 * rules["earth_station_not_earlier_years"]["value"]).isoformat(), "site": dur["ised_earth_station_site"]["days"]}), "ised_earth_station")
        assumptions.append("earth_station")

    if export is not False:
        ex_start, ex_days = back(evidence_due, "export_permit")
        add(Step("export-permit", "export-permit", "export", ex_start, evidence_due, ex_days, "export"), "export_permit")
        assumptions.append("export" if export else "export_unknown")

    add(Step("registration", "space-object-registration", "registration", None, None, None, "registration", kind="rule"))
    add(Step("launch", None, "launch", None, launch, None, "launch", kind="rule"))
    if parse_date(text) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(text).strip()):
        assumptions.append("launch_date_coarse")
    return Timeline(launch, str(text), today, steps, assumptions)
