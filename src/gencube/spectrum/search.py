"""Frequency search: candidate bands by licensing route, with known occupancy from imported data.

For each link of the mission's radio plan the search lists the allocations that fit the
route, the service and the direction, checks the necessary bandwidth against the band, and
shows the imported records near each candidate. It ends with what it cannot see. It is a
first sift before talking to ISED and, for amateur bands, the IARU panel; it performs no
interference analysis.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from gencube.regulatory.context import Context, Missing
from gencube.regulatory.i18n import notice
from gencube.regulatory.route import recommend

from .allocations import Allocation, AllocationTable, load_allocations
from .i18n import t
from .importers import Occupancy
from .links import fields_filled, mission_paths
from .store import SOURCES

SERVICE_WORDS = (("amateur", "amateur_satellite"), ("operation", "space_operation"), ("exploitation", "space_operation"),
                 ("exploration", "earth_exploration_satellite"), ("research", "space_research"), ("recherche", "space_research"))


@dataclass
class Need:
    link: str
    direction: str
    services: list[str]
    service_basis: str  # stated, purpose, route
    frequency_mhz: float | None
    bandwidth_khz: float | None
    emission: str | None


@dataclass
class Candidate:
    row: Allocation
    fits: bool | None
    holds_request: bool
    counts: dict[str, int]
    nearby: list[Occupancy]
    on_channel: int | None


@dataclass
class SearchReport:
    route: str | None
    route_given: bool
    sdm: bool
    sdm_possible: bool | None
    needs: list[Need]
    candidates: dict[str, list[Candidate]]
    store_info: dict[str, dict | None]
    table: AllocationTable
    filings: list[str]
    orbit: dict
    root: str | None = None

    def fields(self, lang: str) -> list[dict]:
        return fields_filled(self.filings, lang, self.root)

    def blind_spots(self, lang: str) -> list[str]:
        out = []
        for source in SOURCES:
            info = self.store_info.get(source)
            if info is None:
                out.append(t(f"search.blind.not_imported.{source}", lang))
            else:
                out.append(t("search.blind.imported", lang, source=t(f"search.source.{source}", lang), date=info["imported"], count=info["records"], file=info["file"]))
        for key in ("satnogs_crowd", "itu_detail", "iaru_list", "terrestrial", "foreign", "planned", "no_analysis", "allocations", "canada"):
            out.append(t(f"search.blind.{key}", lang))
        return out

    def as_dict(self, lang: str) -> dict:
        links = {}
        for need in self.needs:
            links[need.link] = {
                "direction": need.direction, "services": need.services, "services_from": need.service_basis,
                "requested_frequency_mhz": need.frequency_mhz, "necessary_bandwidth_khz": need.bandwidth_khz, "emission_designator": need.emission,
                "candidates": [{
                    "row": c.row.id, "band_mhz": [c.row.low_mhz, c.row.high_mhz], "service": c.row.service, "direction": c.row.direction,
                    "status": c.row.status, "footnotes": list(c.row.footnotes), "confidence": c.row.confidence, "source": c.row.source,
                    "bandwidth_fits": c.fits, "holds_requested_frequency": c.holds_request,
                    "known_uses_in_band": c.counts, "known_uses_on_requested_channel": c.on_channel,
                    "nearest": [o.as_dict() for o in c.nearby], "pending": c.row.pending,
                    "note": c.row.note.get(lang) if c.row.note else None,
                } for c in self.candidates[need.link]],
                "write_choice_to": mission_paths(need.link),
            }
        return {"route": self.route, "short_duration_rows": self.sdm, "orbit": self.orbit, "links": links, "fills_fields": self.fields(lang),
                "cannot_see": self.blind_spots(lang), "canada": self.table.raw["canada"]["note"][lang], "notice": notice(lang)}

    def to_markdown(self, lang: str) -> str:
        lines = [f"# {t('search.title', lang)}", "", f"> {notice(lang)}", "", t("search.intro", lang), "",
                 f"- **{t('search.route', lang)}** " + (t(f"search.route_name.{self.route}", lang) if self.route else t("search.route_none", lang)) + ("" if self.route_given or not self.route else f" ({t('search.route_from_mission', lang)})"),
                 f"- **{t('search.orbit', lang)}** " + ", ".join(x for x in (self.orbit.get("type"), f"{self.orbit['apogee_km']:g} km" if self.orbit.get("apogee_km") is not None else None, f"{self.orbit['inclination_deg']:g} deg" if self.orbit.get("inclination_deg") is not None else None) if x)]
        if self.sdm:
            lines.append(f"- {t('search.sdm_on', lang)}")
        elif self.sdm_possible:
            lines.append(f"- {t('search.sdm_possible', lang)}")
        lines.append("")
        for need in self.needs:
            services = ", ".join(self.table.service_name(s, lang) for s in need.services)
            lines += [f"## {t('search.link', lang, link=need.link, direction=t('search.direction.' + need.direction, lang))}", "",
                      f"- {t('search.services', lang)} {services} ({t('search.basis.' + need.service_basis, lang)})",
                      f"- {t('search.requested', lang)} " + (f"{need.frequency_mhz:g} MHz" if need.frequency_mhz is not None else t("search.none_yet", lang)),
                      f"- {t('search.bandwidth', lang)} " + (f"{need.bandwidth_khz:g} kHz" + (f" ({need.emission})" if need.emission else "") if need.bandwidth_khz is not None else t("search.bandwidth_unknown", lang, link=need.link)), ""]
            cands = self.candidates[need.link]
            if not cands:
                lines += [t("search.no_candidate", lang), ""]
                continue
            lines += [f"| {t('search.col.band', lang)} | {t('search.col.service', lang)} | {t('search.col.status', lang)} | {t('search.col.footnotes', lang)} | {t('search.col.fits', lang)} | {t('search.col.uses', lang)} | {t('search.col.confidence', lang)} |", "|---|---|---|---|---|---|---|"]
            for c in cands:
                fits = t("search.fits." + {True: "ok", False: "too_wide", None: "unknown"}[c.fits], lang)
                uses = ", ".join(f"{t('search.source.' + s, lang)} {n}" for s, n in c.counts.items()) or t("search.no_data", lang)
                band = f"{c.row.low_mhz:g}-{c.row.high_mhz:g} MHz" + (f" **{t('search.holds', lang)}**" if c.holds_request else "")
                lines.append(f"| {band} | {self.table.service_name(c.row.service, lang)} | {t('alloc.status.' + c.row.status, lang)} | {', '.join(c.row.footnotes)} | {fits} | {uses} | {t('alloc.confidence.' + c.row.confidence, lang)} |")
            lines.append("")
            for c in cands:
                if c.row.note:
                    lines.append(f"- {c.row.low_mhz:g}-{c.row.high_mhz:g} MHz, {self.table.service_name(c.row.service, lang)}. {c.row.note[lang]}")
                if c.on_channel is not None:
                    lines.append(f"- {c.row.low_mhz:g}-{c.row.high_mhz:g} MHz. {t('search.on_channel', lang, count=c.on_channel)}")
                for o in c.nearby:
                    where = f"{o.low_mhz:g}" + (f"-{o.high_mhz:g}" if o.high_mhz not in (None, o.low_mhz) else "") + " MHz" if o.low_mhz is not None else t("search.no_frequency", lang)
                    extra = "; ".join(x for x in (t('search.direction.' + o.direction, lang) if o.direction else None, o.status, o.detail) if x)
                    lines.append(f"  - {where}, {o.name} [{t('search.source.' + o.source, lang)}]" + (f" ({extra})" if extra else ""))
            lines += ["", t("search.write_to", lang, paths=", ".join(f"`{p}`" for p in dict.fromkeys(mission_paths(need.link).values()))), ""]
        lines += [f"## {t('search.fields_title', lang)}", "", t("search.fields_intro", lang), ""]
        lines += [f"- `{f['filing']}` {f['label']} ({t('search.takes.' + f['takes'], lang)})" for f in self.fields(lang)]
        lines += ["", f"## {t('search.blind_title', lang)}", ""] + [f"- {b}" for b in self.blind_spots(lang)] + [""]
        return "\n".join(lines)


def _services(link: dict, ctx: Context, route: str | None) -> tuple[list[str], str]:
    if route == "amateur":
        return ["amateur_satellite"], "route"
    stated = str(link.get("service") or "").lower()
    found = [sid for word, sid in SERVICE_WORDS if word in stated]
    found = [s for s in dict.fromkeys(found) if s != "amateur_satellite"]
    if found:
        return found, "stated"
    cats = set((ctx.inputs.get("purpose") or {}).get("categories") or [])
    services = ["space_operation"]
    if "earth_observation" in cats or ctx.flag("remote_sensing"):
        services.append("earth_exploration_satellite")
    if cats & {"research", "technology_demonstration"}:
        services.append("space_research")
    return services, "purpose"


def search(ctx: Context, occupancy: list[Occupancy] | None = None, *, route: str | None = None, store_info: dict | None = None,
           nearest: int = 6, guard_khz: float = 25.0, root: str | Path | None = None) -> SearchReport:
    table = load_allocations(root)
    occupancy = occupancy or []
    rec = recommend(ctx, root=root)
    chosen = route or rec.recommended
    sdm = bool(ctx.flag("sdm"))
    count = (ctx.inputs.get("satellites") or {}).get("count")
    life = ctx.get("mission.orbit.lifetime_years")
    try:
        life = float(str(life).split()[0]) if life is not None else None
    except ValueError:
        life = None
    sdm_possible = None if count is None or life is None else (count <= 10 and life <= 3)
    plan = {l["id"]: l for l in ctx.mission.get("radio_plan") or []}
    needs: list[Need] = []
    candidates: dict[str, list[Candidate]] = {}
    for lid, link in (ctx.computed.get("links") or {}).items():
        services, basis = _services(plan[lid], ctx, chosen)
        freq = None if isinstance(link["frequency_mhz"], Missing) else link["frequency_mhz"]
        bw = None if isinstance(link["bandwidth_khz"], Missing) else link["bandwidth_khz"]
        emission = None if isinstance(link["emission_designator"], Missing) else link["emission_designator"]
        direction = link.get("direction") or "both"
        needs.append(Need(lid, direction, services, basis, freq, bw, emission))
        routes_ok = {chosen} if chosen else {"amateur", "developmental", "standard"}
        if chosen == "developmental":
            routes_ok.add("standard")  # the allocation is the same; the licence category differs
        found: list[Candidate] = []
        for row in table.rows:
            if not (routes_ok & set(row.routes) or (sdm and "sdm" in row.routes)):
                continue
            if row.service not in services or not row.serves(direction):
                continue
            inside = [o for o in occupancy if o.overlaps(row.low_mhz, row.high_mhz)]
            counts: dict[str, int] = {}
            for o in inside:
                counts[o.source] = counts.get(o.source, 0) + 1
            centre = freq if freq is not None and row.contains(freq) else None
            ordered = sorted(inside, key=lambda o: abs((o.centre_mhz or 0) - centre) if centre is not None else (o.centre_mhz or 0))
            on_channel = None
            if centre is not None and bw is not None:
                half = (bw / 2.0 + guard_khz) / 1000.0
                on_channel = sum(1 for o in inside if o.overlaps(centre - half, centre + half))
            found.append(Candidate(row, None if bw is None else bw <= row.width_khz, centre is not None, counts, ordered[:nearest], on_channel))
        found.sort(key=lambda c: (not c.holds_request, c.fits is False, c.row.low_mhz))
        candidates[lid] = found
    filings = [f for f in rec.filings]
    orbit = {"type": ctx.mission.get("orbit", {}).get("type"), "apogee_km": ctx.get("computed.orbit.apogee_km"), "inclination_deg": ctx.get("computed.orbit.inclination_deg")}
    return SearchReport(chosen, route is not None, sdm, sdm_possible, needs, candidates, store_info or {s: None for s in SOURCES}, table,
                        filings, orbit, str(root) if root else None)
