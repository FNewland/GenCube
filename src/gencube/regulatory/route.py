"""Which licensing route applies: amateur-satellite with IARU coordination, developmental, or standard.

The recommendation is drawn from the mission's purpose and bands and gives its reasons.
ISED decides the route; its treatment of a university CubeSat is not settled, and that open
point is part of every answer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .definitions import load_routes
from .i18n import notice, t

ROUTES = ("amateur", "developmental", "standard")


@dataclass
class Reason:
    polarity: str  # for, against, unknown
    key: str
    params: dict = field(default_factory=dict)

    def text(self, lang: str) -> str:
        return t(f"route.reason.{self.key}", lang, **self.params)


@dataclass
class Recommendation:
    recommended: str | None
    ised_category: str | None
    assessments: dict[str, list[Reason]]
    eligible: dict[str, bool | None]
    open_point: dict[str, str]
    open_point_source: dict
    route_data: dict
    filings: list[str]

    def as_dict(self, lang: str) -> dict:
        return {
            "recommended": self.recommended,
            "ised_licence_category": self.ised_category,
            "routes": {
                r: {
                    "title": self.route_data[r]["title"][lang],
                    "possible": self.eligible[r],
                    "reasons": [{"weight": x.polarity, "text": x.text(lang)} for x in self.assessments[r]],
                    "note": self.route_data[r]["note"][lang],
                    "source": self.route_data[r]["source"],
                }
                for r in ROUTES
            },
            "open_point": self.open_point[lang],
            "open_point_source": self.open_point_source,
            "filings": self.filings,
            "notice": notice(lang),
        }

    def to_markdown(self, lang: str) -> str:
        lines = [f"# {t('route.title', lang)}", "", f"> {notice(lang)}", ""]
        if self.recommended:
            lines.append(t("route.recommended", lang, route=self.route_data[self.recommended]["title"][lang], category=t(f"route.category.{self.ised_category}", lang)))
        else:
            lines.append(t("route.no_recommendation", lang))
        lines += ["", f"**{t('route.open_point', lang)}** {self.open_point[lang]}", ""]
        for r in ROUTES:
            state = {True: "possible", False: "excluded", None: "undecided"}[self.eligible[r]]
            lines += [f"## {self.route_data[r]['title'][lang]} ({t(f'route.state.{state}', lang)})", "", self.route_data[r]["note"][lang], ""]
            for reason in self.assessments[r]:
                lines.append(f"- {t(f'route.weight.{reason.polarity}', lang)} {reason.text(lang)}")
            lines.append("")
        lines += [f"## {t('route.filings', lang)}", ""] + [f"- {f}" for f in self.filings] + [""]
        return "\n".join(lines)


def recommend(ctx, root: str | Path | None = None) -> Recommendation:
    data = load_routes(root)
    purpose = ctx.inputs.get("purpose") or {}
    cats = set(purpose.get("categories") or [])
    amateur_bands = ctx.flag("amateur_bands")
    remote = ctx.flag("remote_sensing")
    links = ctx.computed.get("links") or {}
    bands = data["amateur_bands_mhz"]
    known = [(k, v["frequency_mhz"]) for k, v in links.items() if isinstance(v["frequency_mhz"], (int, float))]
    outside = [k for k, f in known if not any(lo <= f <= hi for lo, hi in bands)]
    inside = [k for k, f in known if any(lo <= f <= hi for lo, hi in bands)]

    a: list[Reason] = []
    d: list[Reason] = []
    s: list[Reason] = []

    # ---- amateur-satellite --------------------------------------------------
    if amateur_bands is True:
        a.append(Reason("for", "amateur_bands", {"links": ", ".join(inside) or "-"}))
    elif amateur_bands is False:
        a.append(Reason("against", "no_amateur_bands"))
    else:
        a.append(Reason("unknown", "bands_unknown"))
    if outside and inside:
        a.append(Reason("against", "mixed_bands", {"links": ", ".join(outside)}))
    if purpose.get("amateur_component"):
        a.append(Reason("for", "amateur_component"))
    elif cats and not ({"amateur"} & cats):
        a.append(Reason("against", "no_amateur_component"))
    else:
        a.append(Reason("unknown", "amateur_component_unknown"))
    for key, attr, good in (("licensee", "amateur_licensee_responsible", True), ("pecuniary", "pecuniary_interest", False), ("unencrypted", "signals_unencrypted", True)):
        value = purpose.get(attr)
        a.append(Reason("unknown" if value is None else "for" if value is good else "against", f"{key}_{'unknown' if value is None else 'ok' if value is good else 'bad'}"))
    a.append(Reason("for" if purpose.get("formats_published_url") else "unknown", "formats_published" if purpose.get("formats_published_url") else "formats_unknown"))
    if "commercial" in cats:
        a.append(Reason("against", "commercial"))
    experiment = cats & {"research", "technology_demonstration"}
    if experiment and not purpose.get("amateur_component"):
        if purpose.get("administration_direction"):
            a.append(Reason("for", "administration_direction"))
        else:
            a.append(Reason("against", "experimental_no_amateur"))
    if remote and purpose.get("payload_data_use") in ("research", "commercial"):
        a.append(Reason("against", "payload_product"))
    elif remote and purpose.get("payload_data_use") == "amateur_outreach":
        a.append(Reason("for", "payload_outreach"))
    elif remote:
        a.append(Reason("unknown", "payload_use_unknown"))

    # ---- developmental ------------------------------------------------------
    if experiment:
        d.append(Reason("for", "experimental", {"categories": ", ".join(sorted(experiment))}))
    elif cats:
        d.append(Reason("against", "not_experimental"))
    else:
        d.append(Reason("unknown", "purpose_unknown"))
    revenue = purpose.get("revenue")
    if revenue or "commercial" in cats:
        d.append(Reason("against", "revenue"))
    elif revenue is False:
        d.append(Reason("for", "no_revenue"))
    else:
        d.append(Reason("unknown", "revenue_unknown"))
    tl = purpose.get("time_limited")
    d.append(Reason("for" if tl else "against" if tl is False else "unknown", "time_limited" if tl else "not_time_limited" if tl is False else "time_limited_unknown"))
    d.append(Reason("unknown", "ttc_not_developmental"))
    d.append(Reason("for", "no_protection"))

    # ---- standard -----------------------------------------------------------
    s.append(Reason("for", "always_available"))
    if cats & {"commercial", "operational"}:
        s.append(Reason("for", "commercial_or_operational"))
    s.append(Reason("for", "no_small_satellite_track"))

    def verdict(reasons: list[Reason], needs_for: set[str]) -> bool | None:
        if any(r.polarity == "against" for r in reasons):
            return False
        have = {r.key for r in reasons if r.polarity == "for"}
        return True if needs_for <= have else None

    eligible = {
        "amateur": verdict(a, {"amateur_bands", "amateur_component"}),
        "developmental": verdict(d, {"experimental"}),
        "standard": True,
    }
    if not cats:
        recommended = None
    elif eligible["amateur"]:
        recommended = "amateur"
    elif eligible["developmental"]:
        recommended = "developmental"
    else:
        recommended = "standard"
    category = data["routes"][recommended]["ised_category"] if recommended else None

    filings = ["debris-assessment", "itu-filing", "ised-space-station"]
    if ctx.flag("canadian_station") is not False:
        filings.append("ised-earth-station")
    if recommended == "amateur" or amateur_bands:
        filings.append("iaru-coordination")
    if remote is not False:
        filings.append("rsssa-licence")
    if ctx.flag("export") is not False:
        filings.append("export-permit")
    filings += ["launch-licence-evidence", "space-object-registration"]
    return Recommendation(recommended, category, {"amateur": a, "developmental": d, "standard": s}, eligible,
                          data["open_point"], data["open_point_source"], data["routes"], filings)
