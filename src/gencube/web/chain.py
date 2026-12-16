"""One mission taken through the whole chain by calling the packages, with the result of each stage kept for the pages.

Nothing is computed here: each stage calls the function its package offers and keeps what comes back. A stage that
raises is reported as "cannot be checked" with the message, never as a pass. Each stage also gives its rows: one line
per check with a result word, used by the status strip and by the findings page.
"""

from __future__ import annotations

import shutil
import threading
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from ..core import Catalogue, apply_options
from ..core.i18n import LANGS
from ..core.values import local
from . import status as S
from .missions import MissionEntry
from .text import both, each, num, t

STAGES = ("configurator", "mechanical", "electrical", "analysis", "documents", "regulatory", "spectrum", "fsw")
PAGE_OF = {"configurator": "backbone", "mechanical": "mechanical", "electrical": "adapters", "analysis": "analysis", "documents": "documents",
           "regulatory": "regulatory", "spectrum": "spectrum", "fsw": "fsw"}
SYNTHETIC_SAMPLE = Path("data") / "spectrum" / "samples" / "satnogs_transmitters_SYNTHETIC.json"


@dataclass
class Settings:
    root: Path
    workdir: Path
    private: Path | None = None        # None: public tier only
    today: date | None = None          # fixes the date shown in the regulatory and spectrum outputs
    default_mission: str | None = None

    def catalogue(self) -> Catalogue:
        return Catalogue(root=self.root, private=self.private, use_private=self.private is not None)


@dataclass
class Row:
    """One line of a stage: what was checked, the result word, the number behind it and what to define next."""

    stage: str
    label: dict[str, str]
    status: str
    number: dict[str, str] | None = None
    next: dict[str, str] | None = None
    anchor: str = ""


@dataclass
class Stage:
    name: str
    data: dict[str, Any] = field(default_factory=dict)
    rows: list[Row] = field(default_factory=list)
    error: str | None = None
    summary: dict[str, str] | None = None

    @property
    def status(self) -> str:
        if self.error:
            return S.UNCHECKABLE
        return S.worst(r.status for r in self.rows)

    def counts(self) -> dict[str, int]:
        out = {s: 0 for s in S.ORDER}
        for r in self.rows:
            out[r.status] += 1
        return out


class Chain:
    """The stages of one mission. Each stage is computed once, on first use."""

    def __init__(self, settings: Settings, entry: MissionEntry):
        self.settings, self.entry = settings, entry
        self.cat = settings.catalogue()
        self.root = settings.root
        self._stages: dict[str, Stage] = {}
        self._extra: dict[Any, Any] = {}
        self._lock = threading.RLock()

    # -- access -------------------------------------------------------------------------------------
    def stage(self, name: str) -> Stage:
        with self._lock:
            if name not in self._stages:
                stage = Stage(name)
                try:
                    getattr(self, f"_{name}")(stage)
                except Exception as exc:  # a stage that cannot run is shown as such; it is never a pass
                    stage.error = _message(exc)
                    stage.rows = [Row(name, both(f"stage.{name}"), S.UNCHECKABLE, {lang: _message(exc, lang) for lang in LANGS})]
                self._stages[name] = stage
            return self._stages[name]

    def stages(self) -> list[Stage]:
        return [self.stage(name) for name in STAGES]

    def need(self, name: str) -> Stage:
        """A stage another stage rests on; its failure is passed on."""
        stage = self.stage(name)
        if stage.error:
            raise RuntimeError(stage.error)
        return stage

    # -- 1. configurator ----------------------------------------------------------------------------
    def _configurator(self, stage: Stage) -> None:
        from ..configurator import Parameters, configure

        design = configure(self.cat, self.entry.path, Parameters())
        report = design.report
        stage.data = {"design": design, "report": report, "profile": self.cat.profile(design.mission.profile)}
        for f in report["findings"]:
            stage.rows.append(Row("configurator", both(f"section.{f['section']}") if t.has(f"section.{f['section']}") else {lang: f["section"] for lang in LANGS},
                                  S.configurator_finding(f["code"], f["severity"]), dict(f["text"]),
                                  both("next.define_upload") if f["code"] == "design_incomplete" else None, anchor="backbone"))
        stage.summary = dict(report["completeness"]["text"])

    # -- 2. mechanical ------------------------------------------------------------------------------
    def mech_run(self, stack: str | None, masses: tuple | None = None, ties: tuple | None = None) -> dict:
        """One stack check, as ``gencube mech check-stack`` makes it, with optional working masses and tie heights."""
        key = ("mech", stack, masses, ties)
        with self._lock:
            if key not in self._extra:
                from ..mech.cli import stack_result_lines
                from ..mech.envelope import check_stack
                from ..mech.mission import stations_from_mission

                mission = self.need("configurator").data["design"].mission
                stations, length, info = stations_from_mission(mission, self.cat, stack, list(masses) if masses else None)
                result = check_stack(stations, length, band_id=info["band"], size=info["size"], ties_mm=list(ties) if ties else None)
                self._extra[key] = {"stack": info["stack"], "result": result, "info": info, "stations": stations, "length_mm": length,
                                    "lines": {lang: stack_result_lines(result, info, lang) for lang in LANGS}}
            return self._extra[key]

    def working_masses(self, stack: str) -> tuple | None:
        """Board masses of the engineering file for one stack, in position order; None when one is not stated there."""
        if not self.entry.engineering:
            return None
        from ..analysis import load_engineering

        parts = load_engineering(self.entry.engineering).get("parts") or {}
        mission = self.need("configurator").data["design"].mission
        out = []
        for sel in mission.stack_parts(stack):
            node = (parts.get(sel.designator) or {}).get("mass")
            value = node.get("value") if isinstance(node, dict) else node
            if value is None:
                return None
            out.append(float(value) * sel.quantity)
        return tuple(out) or None

    def _mechanical(self, stage: Stage) -> None:
        mission = self.need("configurator").data["design"].mission
        runs = [self.mech_run(name) for name in (mission.stacks() or [])]
        stage.data = {"runs": runs}
        for run in runs:
            stage.rows.append(mech_row(run))
        if not runs:
            stage.rows.append(Row("mechanical", both("mech.no_stack"), S.NA))

    # -- 3. electrical ------------------------------------------------------------------------------
    def _electrical(self, stage: Stage) -> None:
        from ..hw import apply_build, board_for
        from ..hw.build import format_plan
        from ..hw.i18n import t as hw_t

        conf = self.need("configurator").data
        design, report = conf["design"], conf["report"]
        builds = []
        for a in report["adapters"]:
            item: dict[str, Any] = {"designator": a["designator"], "part": a["part"], "stack": a.get("stack"), "blank": a.get("blank"), "state": a["status"]}
            name = {lang: f"{a['designator']} ({a['part']})" for lang in LANGS}
            build = design.builds.get(a["designator"])
            if a["status"] == "no_pin_table":
                item["status"] = S.UNCHECKABLE
                stage.rows.append(Row("electrical", name, S.UNCHECKABLE, both("hwpage.no_pin_table"), both("next.upload_pins"), "adapters"))
            elif build is None or str(build.blank) == "none":
                item["status"] = S.INFO
                stage.rows.append(Row("electrical", name, S.INFO, both("hwpage.none_needed"), None, "adapters"))
            else:
                part = apply_options(self.cat.part(build.target_part), build.target_options) if self.cat.has("part", build.target_part) else None
                board = board_for(build)
                result = apply_build(build, board, part)
                item.update(build=build, result=result, board=board.id, plan=format_plan(result),
                            status=S.FAILS if not result.safe else (S.MEETS if result.verified else S.UNCHECKABLE),
                            findings=[{"status": S.HW_FINDING[f.severity], "severity": f.severity, "text": {lang: hw_t("hw.build." + f.code, lang, **f.params) for lang in LANGS}}
                                      for f in sorted(result.findings, key=lambda f: ("error", "incomplete", "warning", "info").index(f.severity))],
                            verdict={lang: hw_t("hw.report.build_unsafe", lang, count=len(result.errors)) if not result.safe
                                     else hw_t("hw.report.build_safe" if result.verified else "hw.report.build_safe_incomplete", lang) for lang in LANGS})
                open_items = sum(1 for f in result.findings if f.severity == "incomplete")
                stage.rows.append(Row("electrical", name, item["status"],
                                      both("hwpage.row_number", cases=result.single_link_tried, errors=len(result.errors), open=open_items),
                                      both("next.supply_voltage") if open_items else None, "adapters"))
            builds.append(item)
        stage.data = {"builds": builds}
        if not builds:
            stage.rows.append(Row("electrical", both("hwpage.no_board"), S.NA))

    # -- 4. analysis --------------------------------------------------------------------------------
    def _analysis(self, stage: Stage) -> None:
        from ..analysis import envelope, lifetime, load_engineering, resolve
        from ..analysis.common import Envelope
        from ..analysis.i18n import t as an_t

        report = self.need("configurator").data["report"]
        missing = envelope.missing_tables(self.root)
        if missing:
            raise RuntimeError(an_t("cli.missing_tables", "en", ids=", ".join(missing)))
        eng = load_engineering(self.entry.engineering) if self.entry.engineering else {}
        design = resolve(self.entry.path, eng, self.cat, design_report=report)
        results = envelope.check(design, self.root)
        mass, unknown = envelope.predicted_mass_kg(design, self.root)
        curve = None if unknown or mass is None else lifetime.decay_curve(design, self.root, mass)
        modes = []
        for mode in design.mode_ids():
            power, missing_power = design.mode_power(mode)
            modes.append({"id": mode, "power_w": power, "unknown": missing_power})
        assumptions = {a: Envelope.load(a, self.root).assumptions() for a in results}
        stage.data = {"design": design, "engineering": eng, "results": results, "mass_kg": mass, "mass_unknown": unknown, "curve": curve, "modes": modes,
                      "assumptions": assumptions, "has_engineering": bool(self.entry.engineering)}
        for analysis_id, res in results.items():
            title = each(lambda lang: an_t("title." + analysis_id, lang))
            needed = each(lambda lang: " ".join(an_t(k, lang, **p) for k, p in res.needed)) if res.needed else None
            first_open = True
            for c in res.checks:
                st = S.ANALYSIS[c.status]
                row = Row("analysis", each(lambda lang: check_label(c, lang)), st, each(lambda lang: check_number(c, lang)), None, f"analysis#{analysis_id}")
                if st in S.OPEN and first_open and needed:
                    row.next, first_open = needed, False
                stage.rows.append(row)
            whole = S.ANALYSIS[res.worst]
            if S.ORDER.index(whole) < S.ORDER.index(S.worst(S.ANALYSIS[c.status] for c in res.checks)):
                outside = each(lambda lang: "; ".join(an_t("cli.outside", lang, axis=o["axis"], value=o["value"], grid=o["grid"]) for o in res.outside)
                               or t("analysis.not_looked_up", lang))
                stage.rows.append(Row("analysis", title, whole, outside, needed, f"analysis#{analysis_id}"))

    # -- 5. documents -------------------------------------------------------------------------------
    def _documents(self, stage: Stage) -> None:
        from ..generate import build_all

        an = self.need("analysis").data
        docs = build_all(an["design"], an["engineering"], self.cat, self.root)
        stage.data = {"docs": docs}
        stage.rows.append(Row("documents", both("docs.row"), S.INFO, both("docs.row_number", count=len(docs)), None, "documents"))

    # -- 6. regulatory ------------------------------------------------------------------------------
    def _regulatory(self, stage: Stage) -> None:
        from ..regulatory import build_pack, find_organisation, load_inputs
        from ..regulatory.context import analysis_lifetime, build_context, load_mission
        from ..regulatory.i18n import t as reg_t

        report = self.need("configurator").data["report"]
        mission = load_mission(self.entry.path, self.root)
        # the organisation profile lives in the private store: it is read only when that store is in use
        organisation = find_organisation(mission.organisation, private=self.settings.private) if self.settings.private else None
        inputs = load_inputs(self.entry.regulatory_inputs)
        life = analysis_lifetime(mission, self.entry.engineering, report, self.root)
        ctx = build_context(mission, organisation, inputs, today=self.settings.today, root=self.root, lifetime=life)
        pack = build_pack(ctx, root=self.root)
        stage.data = {"ctx": ctx, "pack": pack, "has_inputs": bool(self.entry.regulatory_inputs), "organisation": organisation is not None}
        rec = pack.route
        stage.rows.append(Row("regulatory", each(lambda lang: reg_t("route.title", lang)), S.INFO if rec.recommended else S.UNKNOWN,
                              each(lambda lang: reg_t("route.recommended", lang, route=rec.route_data[rec.recommended]["title"][lang],
                                                      category=reg_t(f"route.category.{rec.ised_category}", lang)) if rec.recommended else reg_t("route.no_recommendation", lang)),
                              {lang: rec.open_point[lang] for lang in LANGS}, "regulatory#route"))
        tl = pack.timeline
        if tl is None:
            stage.rows.append(Row("regulatory", each(lambda lang: reg_t("timeline.title", lang)), S.UNKNOWN, each(lambda lang: reg_t("timeline.no_date", lang)),
                                  both("next.launch_date"), "regulatory#timeline"))
        else:
            stage.rows.append(Row("regulatory", each(lambda lang: reg_t("timeline.title", lang)), S.MEETS if tl.can_be_met else S.FAILS,
                                  each(lambda lang: reg_t("timeline.ok" if tl.can_be_met else "timeline.cannot", lang)), None, "regulatory#timeline"))
        debris = {lang: pack.debris.as_dict(lang) for lang in LANGS}
        stage.data["debris"] = debris
        rules = debris["en"]["rules"]
        open_rules = [r for r in rules if r["state"] in ("unknown", "fail")]
        stage.rows.append(Row("regulatory", each(lambda lang: reg_t("debris.title", lang)), S.DEBRIS[pack.debris.state],
                              both("reg.debris_number", open=len([r for r in rules if r["state"] == "unknown"]), failed=len([r for r in rules if r["state"] == "fail"]),
                                   met=len([r for r in rules if r["state"] == "pass"]), total=len(rules)),
                              both("next.debris") if open_rules else None, "regulatory#debris"))
        for i, rule in enumerate(rules):
            if rule["state"] in ("unknown", "fail"):
                stage.rows.append(Row("regulatory", {lang: f"{reg_t('debris.title', lang)}, {rule['rule']}" for lang in LANGS}, S.DEBRIS[rule["state"]],
                                      {lang: debris[lang]["rules"][i]["requirement"] for lang in LANGS},
                                      {lang: ", ".join(rule.get("complete_at") or []) for lang in LANGS} if rule.get("complete_at") else None, "regulatory#debris"))
        for n, result in enumerate(pack.results, 1):
            counts = result.counts()
            if result.applies is False:
                continue
            blank = counts["missing"] + counts["to_write"]
            stage.rows.append(Row("regulatory", {lang: result.definition.title[lang] for lang in LANGS}, S.UNKNOWN if blank else S.INFO,
                                  both("reg.filing_number", filled=counts["filled"], missing=counts["missing"], to_write=counts["to_write"], na=counts["not_applicable"]),
                                  both("next.filing", paths=len(result.missing_paths())) if blank else None, f"regulatory#filing-{n}"))

    # -- 7. spectrum --------------------------------------------------------------------------------
    def spectrum_sources(self) -> dict:
        """Which occupancy data can be used: what is imported in the private store, and the synthetic sample of the repository."""
        info = None
        if self.settings.private:
            from ..spectrum.store import OccupancyStore

            info = OccupancyStore(self.settings.private, self.root).info()
        return {"store": info, "store_has_data": bool(info and any(info.values())), "sample": (self.root / SYNTHETIC_SAMPLE).is_file()}

    def spectrum_run(self, source: str | None = None) -> dict:
        """The frequency search with one data source: ``store`` (imported data), ``sample`` (synthetic) or ``none``."""
        sources = self.spectrum_sources()
        if source not in ("store", "sample", "none"):
            source = "store" if sources["store_has_data"] else ("sample" if sources["sample"] else "none")
        if source == "store" and not sources["store_has_data"]:
            source = "none"
        key = ("spectrum", source)
        with self._lock:
            if key not in self._extra:
                from ..spectrum.importers import IMPORTERS
                from ..spectrum.search import search
                from ..spectrum.store import SOURCES, OccupancyStore

                ctx = self.need("regulatory").data["ctx"]
                occupancy, info = [], {s: None for s in SOURCES}
                if source == "store":
                    store = OccupancyStore(self.settings.private, self.root)
                    occupancy, info = store.load(), store.info()
                elif source == "sample":
                    path = self.root / SYNTHETIC_SAMPLE
                    occupancy = IMPORTERS["satnogs"](str(path), satellites=None, layout=None, columns={}, root=self.root)
                    info["satnogs"] = {"imported": ctx.today.isoformat(), "file": path.name, "records": len(occupancy)}
                report = search(ctx, occupancy, store_info=info, root=self.root)
                self._extra[key] = {"source": source, "report": report, "records": len(occupancy), "sources": sources}
            return self._extra[key]

    def _spectrum(self, stage: Stage) -> None:
        run = self.spectrum_run()
        stage.data = run
        suffix = {lang: (" " + t("spectrum.synthetic_short", lang)) if run["source"] == "sample" else "" for lang in LANGS}
        for need in run["report"].needs:
            cands = run["report"].candidates[need.link]
            if need.frequency_mhz is None:
                stage.rows.append(Row("spectrum", both("spectrum.row", link=need.link), S.UNKNOWN,
                                      {lang: t("spectrum.no_frequency", lang, count=len(cands), bandwidth=num(need.bandwidth_khz, 2, lang) or "?", emission=need.emission or "?") + suffix[lang]
                                       for lang in LANGS}, both("next.frequency"), "spectrum"))
            else:
                stage.rows.append(Row("spectrum", both("spectrum.row", link=need.link), S.INFO,
                                      {lang: t("spectrum.requested", lang, frequency=num(need.frequency_mhz, 3, lang), count=len(cands)) + suffix[lang] for lang in LANGS},
                                      both("next.coordination"), "spectrum"))
        if not run["report"].needs:
            stage.rows.append(Row("spectrum", both("stage.spectrum"), S.UNKNOWN, both("spectrum.no_links"), both("next.radio_plan"), "spectrum"))

    # -- 8. flight software -------------------------------------------------------------------------
    def fsw_run(self, lang: str) -> dict:
        """The flight software tree of the mission in one language, written in the work folder by ``generate_mission``."""
        key = ("fsw", lang)
        with self._lock:
            if key not in self._extra:
                from ..core import read_yaml
                from ..fsw.mission import generate_mission
                from ..fsw.records import ProtocolStore

                out = self.settings.workdir / "out" / self.entry.key / "fsw" / lang
                if out.exists():
                    shutil.rmtree(out)
                store = ProtocolStore(self.root, self.settings.private, use_private=self.settings.private is not None)
                summary = generate_mission(self.entry.path, out, self.cat, store, self.entry.bindings, lang)
                self._extra[key] = {"out": out, "summary": summary, "units": summary["units"], "modes": read_yaml(out / "mode_table.yaml"),
                                    "dictionary": read_yaml(out / "dictionary.yaml"), "fdir": read_yaml(out / "fdir_limits.yaml"),
                                    "xtce": Path(summary["xtce"]), "has_bindings": bool(self.entry.bindings)}
            return self._extra[key]

    def _fsw(self, stage: Stage) -> None:
        run = self.fsw_run("en")
        stage.data = run
        s, units = run["summary"], run["units"]
        generated = s["units_generated"]
        if s["stand_ins"]:
            stage.rows.append(Row("fsw", both("fsw.row_stand_in"), S.UNKNOWN, both("fsw.stand_in_number", count=len(s["stand_ins"]), total=generated, units=", ".join(s["stand_ins"])),
                                  both("next.unit_records"), "fsw"))
        for m in s["units_without_record"]:
            stage.rows.append(Row("fsw", both("fsw.row_no_record", unit=m["designator"]), S.UNKNOWN, {lang: "; ".join(m["needs"]) or m["status"] for lang in LANGS},
                                  both("next.unit_records"), "fsw"))
        for designator, needs in (s.get("needs") or {}).items():
            stage.rows.append(Row("fsw", both("fsw.row_needs", unit=designator), S.UNKNOWN, {lang: "; ".join(needs) for lang in LANGS}, None, "fsw"))
        bad = [d for d, v in s["validation"].items() if not v["valid"]]
        if bad:
            stage.rows.append(Row("fsw", both("fsw.row_invalid"), S.FAILS, {lang: ", ".join(bad) for lang in LANGS}, None, "fsw"))
        limits = run["fdir"]["limits"]
        empty = [r for r in limits if r.get("low") is None and r.get("high") is None and r.get("action") is None]
        if empty:
            stage.rows.append(Row("fsw", both("fsw.row_limits"), S.UNKNOWN, both("fsw.limits_number", empty=len(empty), total=len(limits)), both("next.limits"), "fsw"))
        if generated:
            stage.rows.append(Row("fsw", both("fsw.row_compiled"), S.UNCHECKABLE, both("fsw.compiled_number"), both("next.fprime_build"), "fsw"))
        if not units:
            stage.rows.append(Row("fsw", both("stage.fsw"), S.NA, both("fsw.no_units")))


# ---- helpers shared with the pages -----------------------------------------------------------------

def _message(exc: Exception, lang: str = "en") -> str:
    if hasattr(exc, "message"):
        try:
            return exc.message(lang)
        except Exception:
            pass
    return f"{type(exc).__name__}: {exc}"[:600]


def check_label(c, lang: str) -> str:
    from ..analysis.i18n import t as an_t

    return an_t(c.key, lang, **c.params) if c.params else an_t(c.key, lang)


def check_number(c, lang: str) -> str:
    from ..analysis.i18n import t as an_t

    parts = []
    if c.value is not None:
        parts.append(f"{num(c.value, 2, lang)} {c.unit}".rstrip())
    if c.limit is not None:
        parts.append(an_t("cli.limit", lang, limit=num(c.limit, 2, lang), unit=c.unit).rstrip())
    if c.margin is not None:
        parts.append(an_t("cli.margin", lang, margin=num(c.margin, 2, lang), unit=c.margin_unit).rstrip())
    return (" ; " if lang == "fr" else "; ").join(parts)


def mech_status(result) -> str:
    """A stack whose masses are not all recorded is unknown, whatever the margins computed on assumed masses say."""
    if not result.complete:
        return S.UNKNOWN
    return S.MEETS if result.ok else S.FAILS


def mech_row(run: dict) -> Row:
    result = run["result"]
    spans = result.spans
    worst_joint = min((sp.mos_joint for sp in spans), default=None)
    mode = min((sp.first_mode_lower_bound_hz for sp in spans), default=None)
    number = {lang: t("mech.row_number", lang, margin=num(worst_joint, 2, lang) or "?", mode=num(mode, 0, lang) or "?", mass=num(result.total_mass_g, 0, lang),
                      length=num(result.stack_length_mm, 1, lang)) + ("" if result.complete else " " + t("mech.assumed_masses", lang)) for lang in LANGS}
    nxt = None
    if not result.complete:
        nxt = both("next.board_masses")
    elif result.proposed_ties_mm:
        nxt = {lang: t("next.tie", lang, z=", ".join(num(z, 1, lang) for z in result.proposed_ties_mm)) for lang in LANGS}
    return Row("mechanical", both("mech.row", stack=run["stack"] or "-"), mech_status(result), number, nxt, "mechanical")


def loc(value, lang: str) -> str:
    return local(value, lang) if value is not None else ""
