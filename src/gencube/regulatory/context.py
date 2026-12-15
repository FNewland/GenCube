"""Everything a filing is filled from: the mission file, the organisation profile, the
regulatory inputs and a few values computed from them.

A field of a filing definition names its value by a dotted path that starts with
``mission``, ``organisation``, ``inputs`` or ``computed``. ``[]`` in a path walks every
item of a list or mapping (``mission.radio_plan[].frequency_mhz``). ``resolve`` returns
the values found, and for each one that is absent the concrete path to complete.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from gencube.core import Catalogue, MissionProject
from gencube.core.errors import GencubeError
from gencube.core.io import load_file

from .definitions import load_routes
from .i18n import t
from .inputs import RegulatoryInputs, load_inputs
from .organisation import Organisation, find_organisation

EARTH_RADIUS_KM = 6378.137
MU_KM3_S2 = 398600.4418
#: smallest dimension of the CubeSat sizes GenCube serves: the 100 mm cross-section of the CubeSat Design Specification
SMALLEST_DIMENSION_CM = 10.0
_VALUE_KEYS = {"value", "unit", "ref", "source", "confidence", "tier", "note"}
CANADA = {"canada", "ca", "can"}


@dataclass(frozen=True)
class Missing:
    """A computed value that could not be worked out; ``hint`` is the path to complete."""

    hint: str


@dataclass
class Item:
    label: str | None
    value: Any
    path: str

    @property
    def filled(self) -> bool:
        return not _empty(self.value)


def _empty(value: Any) -> bool:
    return value is None or isinstance(value, Missing) or value == "" or value == [] or value == {}


def unwrap(value: Any, lang: str = "en") -> Any:
    """Turn a core Value mapping into its value (with unit), and a per-language text into one string."""
    if isinstance(value, dict):
        if "value" in value and set(value) <= _VALUE_KEYS:
            inner = value.get("value")
            if inner is None:
                return None
            return f"{inner} {value['unit']}" if value.get("unit") and isinstance(inner, str) else inner
        if value and set(value) <= {"en", "fr"}:
            return value.get(lang) or value.get("en") or next(iter(value.values()))
        if "name" in value and set(value) <= {"name", "version"}:
            return " ".join(str(v) for v in (value["name"], value.get("version")) if v)
        if set(value) <= _VALUE_KEYS and "value" not in value:
            return None
    return value


def _label_of(key: Any, node: Any) -> str:
    if isinstance(node, dict):
        for name in ("id", "name"):
            if isinstance(node.get(name), str):
                return node[name]
    return str(key)


@dataclass
class Context:
    mission: dict
    organisation: dict | None
    inputs: dict
    computed: dict
    lang: str = "en"
    variant: str = "standard"
    flags: dict[str, bool | None] = field(default_factory=dict)
    mission_model: MissionProject | None = None
    organisation_model: Organisation | None = None
    inputs_model: RegulatoryInputs | None = None
    today: date = field(default_factory=date.today)

    # ---- path resolution -------------------------------------------------------
    def root(self, name: str) -> Any:
        return {"mission": self.mission, "organisation": self.organisation, "inputs": self.inputs, "computed": self.computed}[name]

    def resolve(self, path: str, lang: str | None = None) -> list[Item]:
        lang = lang or self.lang
        root_name, _, rest = path.partition(".")
        node = self.root(root_name)
        if node is None:  # no organisation profile
            return [Item(None, None, path.replace("[]", ""))]
        items = [Item(None, node, root_name)]
        for step in rest.split("."):
            many = step.endswith("[]")
            key = step[:-2] if many else step
            nxt: list[Item] = []
            for it in items:
                cur = it.value
                if isinstance(cur, Missing):
                    nxt.append(it)
                    continue
                child = cur.get(key) if isinstance(cur, dict) else None
                here = f"{it.path}.{key}"
                if not many:
                    nxt.append(Item(it.label, child, here))
                elif isinstance(child, dict) and child:
                    nxt.extend(Item(str(k), v, f"{here}.{k}") for k, v in child.items())
                elif isinstance(child, list) and child:
                    nxt.extend(Item(_label_of(i, v), v, f"{here}[{_label_of(i, v)}]") for i, v in enumerate(child))
                else:
                    nxt.append(Item(it.label, None, here))
            items = nxt
        out = []
        for it in items:
            if isinstance(it.value, Missing):
                out.append(Item(it.label, None, it.value.hint))
            else:
                out.append(Item(it.label, unwrap(it.value, lang), it.path))
        return out

    def get(self, path: str, lang: str | None = None) -> Any:
        """Single value of a path without ``[]``; None when absent."""
        items = self.resolve(path, lang)
        return items[0].value if items and items[0].filled else None

    def flag(self, name: str | None) -> bool | None:
        """True, False, or None when the condition cannot be decided from the data."""
        if not name or name == "always":
            return True
        return self.flags.get(name)


# ---- building the context -------------------------------------------------------

def load_mission(path: str | Path, root: str | Path | None = None) -> MissionProject:
    """Read a mission file; references into the public catalogue are followed when the catalogue is found."""
    try:
        return Catalogue(root=root, use_private=False).load_file(path, expect="gencube.mission/1")
    except GencubeError:
        raise
    except Exception:
        return load_file(path, expect="gencube.mission/1")


def _in_bands(frequency: float | None, bands: list[list[float]]) -> bool:
    return frequency is not None and any(lo <= frequency <= hi for lo, hi in bands)


def _num(value: Any) -> float | None:
    value = unwrap(value)
    try:
        return float(value) if value is not None and not isinstance(value, bool) else None
    except (TypeError, ValueError):
        return None


def period_minutes(apogee_km: float, perigee_km: float) -> float:
    a = EARTH_RADIUS_KM + (apogee_km + perigee_km) / 2.0
    return round(2 * math.pi * math.sqrt(a**3 / MU_KM3_S2) / 60.0, 2)


def _links(mission: dict, inputs: dict, lang: str, root) -> dict[str, dict]:
    from gencube.spectrum.allocations import load_allocations
    from gencube.spectrum.emission import EmissionError, necessary_bandwidth

    table = load_allocations(root)
    out: dict[str, dict] = {}
    for link in mission.get("radio_plan") or []:
        lid = link["id"]
        detail = (inputs.get("links") or {}).get(lid) or {}
        freq = _num(link.get("frequency_mhz"))
        bw = _num(link.get("bandwidth_khz"))
        entry: dict[str, Any] = {"id": lid, "direction": link.get("direction"), "frequency_mhz": freq if freq is not None else Missing(f"mission.radio_plan[{lid}].frequency_mhz")}
        emission = None
        if detail.get("modulation") and detail.get("data_rate_bps"):
            try:
                emission = necessary_bandwidth(detail["modulation"], detail["data_rate_bps"], deviation_hz=detail.get("deviation_hz"), coding_rate=detail.get("coding_rate"), root=root)
            except EmissionError:
                emission = None
        need = f"inputs.links.{lid}.modulation" if not detail.get("modulation") else f"inputs.links.{lid}.data_rate_bps" if not detail.get("data_rate_bps") else f"inputs.links.{lid}.deviation_hz"
        if detail.get("emission_designator"):
            entry["emission_designator"] = detail["emission_designator"]
            entry["emission_basis"] = "stated"
        elif emission:
            entry["emission_designator"] = emission.designator
            entry["emission_basis"] = f"derived: {emission.formula}; {emission.source}; formula record {emission.confidence}"
        else:
            entry["emission_designator"] = Missing(need)
        entry["emission_description"] = emission.description.get(lang, emission.description.get("en")) if emission else Missing(need)
        if bw is None and emission:
            bw = round(emission.bandwidth_hz / 1000.0, 3)
        entry["bandwidth_khz"] = bw if bw is not None else Missing(f"mission.radio_plan[{lid}].bandwidth_khz")
        if freq is not None and bw is not None:
            entry["frequency_low_mhz"] = round(freq - bw / 2000.0, 6)
            entry["frequency_high_mhz"] = round(freq + bw / 2000.0, 6)
        else:
            hint = f"mission.radio_plan[{lid}].frequency_mhz" if freq is None else f"mission.radio_plan[{lid}].bandwidth_khz"
            entry["frequency_low_mhz"] = entry["frequency_high_mhz"] = Missing(hint)
        rows = [r for r in table.at(freq)] if freq is not None else []
        direction = link.get("direction") or "both"
        rows = [r for r in rows if r.serves(direction)] or rows
        api = detail.get("api_range_mhz")
        if api and len(api) == 2:
            entry["range_low_mhz"], entry["range_high_mhz"] = api
        elif rows:
            entry["range_low_mhz"] = min(r.low_mhz for r in rows)
            entry["range_high_mhz"] = max(r.high_mhz for r in rows)
        else:
            entry["range_low_mhz"] = entry["range_high_mhz"] = Missing(f"inputs.links.{lid}.api_range_mhz")
        if rows:
            entry["allocation"] = "; ".join(
                f"{r.low_mhz:g}-{r.high_mhz:g} MHz {table.service_name(r.service, lang)} ({t('alloc.status.' + r.status, lang)}{', ' + ', '.join(r.footnotes) if r.footnotes else ''}; {t('confidence.' + r.confidence, lang)})" for r in rows)
            entry["allocation_rows"] = [r.id for r in rows]
        else:
            entry["allocation"] = Missing(f"mission.radio_plan[{lid}].frequency_mhz")
        eirp_dbw = detail.get("eirp_dbw")
        if eirp_dbw is None and detail.get("tx_power_w") and detail.get("antenna_gain_dbi") is not None:
            eirp_dbw = 10 * math.log10(detail["tx_power_w"]) + detail["antenna_gain_dbi"]
        entry["eirp_w"] = round(10 ** (eirp_dbw / 10.0), 3) if eirp_dbw is not None else Missing(f"inputs.links.{lid}.eirp_dbw")
        out[lid] = entry
    return out


def analysis_lifetime(mission: MissionProject | str | Path, engineering=None, design_report=None, root: str | Path | None = None) -> dict:
    """Orbital lifetime from deployment as gencube.analysis computes it, or the reason it is not available.

    The longest of the solar-activity cases is taken. A design with a mass still unknown gives no figure:
    a lighter body decays sooner, so a partial mass would understate the lifetime.
    """
    try:
        from gencube.analysis import envelope as analysis_envelope
        from gencube.analysis import lifetime as analysis_lifetime_model
        from gencube.analysis.design import resolve

        cat = Catalogue(root=root, use_private=False)
        design = resolve(mission, engineering, cat, design_report=design_report)
        mass, unknown = analysis_envelope.predicted_mass_kg(design, root)
        if unknown:
            return {"available": False, "reason": "mass_unknown", "items": ", ".join(unknown)}
        result = analysis_lifetime_model.lookup(design, root, mass_kg=mass)
        life = result.values.get("lifetime_years")
        if not life:
            return {"available": False, "reason": "no_result", "items": ""}
        case = max(life, key=lambda k: life[k])
        return {"available": True, "years": round(float(life[case]), 2), "case": case, "all": {k: round(float(v), 2) for k, v in life.items()}}
    except (GencubeError, ValueError, KeyError, FileNotFoundError, ImportError) as exc:
        return {"available": False, "reason": "no_result", "items": str(exc)[:120]}


def post_mission_lifetime(mission_life: float | None, declared_orbital: float | None, declared_post: float | None, computed: dict | None) -> dict:
    """Time in orbit after the end of operational life, for rule D10, with the basis of the figure.

    The orbital lifetime is the one gencube.analysis computed when there is one, otherwise the figure typed
    into the regulatory inputs (a declared figure). With an orbital lifetime and an operational life the
    post-mission time is their difference; a typed post-mission figure that is smaller than that difference
    does not replace it.
    """
    computed = computed or {"available": False, "reason": "not_run", "items": ""}
    orbital = computed["years"] if computed.get("available") else declared_orbital
    basis = "computed" if computed.get("available") else ("declared" if declared_orbital is not None else None)
    out: dict[str, Any] = {"orbital_lifetime_years": orbital, "orbital_basis": basis, "operational_life_years": mission_life,
                           "declared_post_mission_years": declared_post, "analysis": computed}
    if orbital is not None and mission_life is not None:
        derived = round(max(float(orbital) - float(mission_life), 0.0), 2)
        out.update(post_mission_lifetime_years=derived, basis=f"{basis}_orbital")
        if declared_post is not None and abs(float(declared_post) - derived) > 0.05:
            out["inconsistent"] = True
            out["post_mission_lifetime_years"] = max(derived, float(declared_post))
    elif declared_post is not None:
        out.update(post_mission_lifetime_years=float(declared_post), basis="declared_post")
        if orbital is not None and float(declared_post) > float(orbital) + 0.05:
            out["inconsistent"] = True
    else:
        out["post_mission_lifetime_years"] = Missing("mission.orbit.lifetime_years" if orbital is not None else "inputs.debris.post_mission_lifetime_years")
        out["basis"] = None
    key = "lifetime_inconsistent" if out.get("inconsistent") else (f"lifetime_{out['basis']}" if out.get("basis") else None)
    if key:
        params = {"orbital": orbital if orbital is not None else "-", "life": mission_life if mission_life is not None else "-",
                  "declared": declared_post if declared_post is not None else "-", "case": computed.get("case") or "-"}
        out["basis_text"] = {lang: t(f"debris.detail.{key}", lang, **params) for lang in ("en", "fr")}
    else:
        out["basis_text"] = Missing("inputs.debris.post_mission_lifetime_years")
    if out["orbital_lifetime_years"] is None:
        out["orbital_lifetime_years"] = Missing("inputs.debris.orbital_lifetime_years")
    return out


def build_context(
    mission: MissionProject,
    organisation: Organisation | None = None,
    inputs: RegulatoryInputs | None = None,
    *,
    lang: str | None = None,
    variant: str | None = None,
    today: date | None = None,
    root: str | Path | None = None,
    lifetime: dict | None = None,
) -> Context:
    inputs = inputs or RegulatoryInputs()
    lang = lang or mission.language
    m = mission.model_dump(mode="json", by_alias=True, exclude_none=True)
    i = inputs.model_dump(mode="json", by_alias=True)
    o = organisation.model_dump(mode="json", by_alias=True) if organisation else None
    if o is not None:
        # keep only the earth stations the mission names, when it names any of the profile's
        wanted = {g.name for g in mission.ground_stations}
        chosen = {k: v for k, v in o["earth_stations"].items() if k in wanted or v.get("name") in wanted}
        if chosen:
            o["earth_stations"] = chosen
    today = today or date.today()
    routes = load_routes(root)

    # orbit
    alt = _num((m.get("orbit") or {}).get("altitude_km"))
    apogee = i["orbit"].get("apogee_km") if i["orbit"].get("apogee_km") is not None else alt
    perigee = i["orbit"].get("perigee_km") if i["orbit"].get("perigee_km") is not None else alt
    incl = i["orbit"].get("inclination_deg")
    if incl is None:
        incl = _num((m.get("orbit") or {}).get("inclination_deg"))
    orbit = {
        "apogee_km": apogee if apogee is not None else Missing("mission.orbit.altitude_km"),
        "perigee_km": perigee if perigee is not None else Missing("mission.orbit.altitude_km"),
        "inclination_deg": incl if incl is not None else Missing("mission.orbit.inclination_deg"),
        "sun_synchronous": (m.get("orbit") or {}).get("type") == "sso" if (m.get("orbit") or {}).get("type") not in (None, "undecided") else Missing("mission.orbit.type"),
        "period_min": period_minutes(apogee, perigee) if apogee is not None and perigee is not None else Missing("mission.orbit.altitude_km"),
        "apogee_perigee": f"{apogee:g} x {perigee:g} km" if apogee is not None and perigee is not None else Missing("mission.orbit.altitude_km"),
    }

    links = _links(m, i, lang, root)
    uplinks = {k: v for k, v in links.items() if v["direction"] in ("uplink", "both")}
    downlinks = {k: v for k, v in links.items() if v["direction"] in ("downlink", "both")}

    # flags
    amateur_bands = routes["amateur_bands_mhz"]
    freqs = [v["frequency_mhz"] for v in links.values() if not isinstance(v["frequency_mhz"], Missing)]
    services = " ".join(str(l.get("service") or "") for l in m.get("radio_plan") or []).lower()
    reg = m.get("regulatory") or {}
    in_amateur = [f for f in freqs if _in_bands(f, amateur_bands)]
    if reg.get("amateur_satellite_service") is True or "amateur" in services or in_amateur:
        amateur_flag: bool | None = True
    elif reg.get("amateur_satellite_service") is False or (freqs and len(freqs) == len(links)):
        amateur_flag = False
    else:
        amateur_flag = None
    stations = list((o or {}).get("earth_stations", {}).values())
    count = i["satellites"].get("count")
    sensor = i["payload_sensor"].get("type")
    dest = (i["export"].get("destination_country") or "").strip().lower()
    propulsion = i["platform"].get("propulsion")
    sdm = bool(i["itu"].get("sdm")) or variant == "res32_sdm"
    flags: dict[str, bool | None] = {
        "amateur_bands": amateur_flag,
        "remote_sensing": reg.get("remote_sensing"),
        "canadian_station": (any((s.get("country") or "").strip().lower() in CANADA for s in stations) if stations else None),
        "apogee_above_600": (apogee > 600 if apogee is not None else None),
        "no_propulsion": (None if propulsion is None else not propulsion),
        "third_party_facilities": ((o or {}).get("control_centre") or {}).get("third_party"),
        "transportable_station": (any(s.get("transportable") for s in stations) if stations else None),
        "constellation": (count > 1 if count else None),
        "elliptical": (abs(apogee - perigee) > 1e-6 if apogee is not None and perigee is not None else None),
        "intersatellite_link": i["itu"].get("intersatellite_network") is not None,
        "active_sensor": (sensor == "active" if sensor else None),
        "passive_radio_sensor": (sensor == "radio_passive" if sensor else None),
        "sun_synchronous": ((m.get("orbit") or {}).get("type") == "sso"),
        "export": (dest not in CANADA if dest else None),
        "not_leo": (apogee > 2000 if apogee is not None else None),
        "sdm": sdm,
    }

    smallest = i["platform"].get("smallest_dimension_cm") or SMALLEST_DIMENSION_CM
    size = m.get("size")
    computed: dict[str, Any] = {
        "today": today.isoformat(),
        "orbit": orbit,
        "links": links,
        "uplinks": uplinks,
        "downlinks": downlinks,
        "platform": {
            "smallest_dimension_cm": smallest,
            "structure_description": {"en": f"{size} CubeSat, GenCube backbone profile {m.get('profile')}", "fr": f"CubeSat {size}, profil de dorsale GenCube {m.get('profile')}"},
        },
        "itu": {
            "network_name": i["satellites"].get("itu_name") or (m.get("identity") or {}).get("short_name") or Missing("inputs.satellites.itu_name"),
            "notifying_administration": "CAN",
            "reference_body": {"en": "Earth", "fr": "Terre"},
            "sdm": sdm,
            "constellation": (count > 1) if count else Missing("inputs.satellites.count"),
        },
        "debris": post_mission_lifetime(_num((m.get("orbit") or {}).get("lifetime_years")), i["debris"].get("orbital_lifetime_years"),
                                        i["debris"].get("post_mission_lifetime_years"), lifetime),
        "export": {"flagged_parts": Missing("mission.parts"), "unknown_parts": Missing("mission.parts")},
        "route": {"ised_category": Missing("inputs.purpose.categories"), "developmental": Missing("inputs.purpose.categories")},
    }
    ctx = Context(mission=m, organisation=o, inputs=i, computed=computed, lang=lang, variant="res32_sdm" if sdm else (variant or "standard"),
                  flags=flags, mission_model=mission, organisation_model=organisation, inputs_model=inputs, today=today)
    _export_flags(ctx, root)
    from .route import recommend  # late import: route needs the context

    rec = recommend(ctx, root=root)
    if rec.recommended:
        computed["route"] = {"ised_category": rec.ised_category, "developmental": rec.recommended == "developmental", "recommended": rec.recommended}
    return ctx


def _export_flags(ctx: Context, root) -> None:
    """List selected parts whose catalogue record flags export control, or leaves it unknown."""
    parts = ctx.mission.get("parts") or []
    if not parts:
        return
    try:
        cat = Catalogue(root=root, use_private=False)
    except GencubeError:
        return
    flagged, unknown = [], []
    for sel in parts:
        try:
            record = cat.part(sel["part"])
        except Exception:
            unknown.append(f"{sel['designator']}: {sel['part']} (record not found)")
            continue
        status = getattr(record.export_control.status, "value", record.export_control.status) if record.export_control else "unknown"
        if status in ("permit_required", "controlled"):
            flagged.append(f"{sel['designator']}: {sel['part']} ({status}; {record.export_control.basis or 'basis not recorded'})")
        elif status in (None, "unknown"):
            unknown.append(f"{sel['designator']}: {sel['part']}")
    ctx.computed["export"] = {"flagged_parts": flagged or ["none"], "unknown_parts": unknown or ["none"]}


def load_all(mission_path, org_path=None, inputs_path=None, *, private=None, lang=None, variant=None, today=None, root=None,
             engineering=None, design_report=None) -> Context:
    """Load everything a pack needs. The orbital lifetime is taken from gencube.analysis when it can compute one
    (``engineering`` and ``design_report`` give it the masses the catalogue lacks); otherwise the typed figure is used and labelled as declared."""
    mission = load_mission(mission_path, root)
    organisation = find_organisation(mission.organisation, private=private, explicit=org_path)
    inputs = load_inputs(inputs_path)
    lifetime = analysis_lifetime(mission, engineering, design_report, root)
    return build_context(mission, organisation, inputs, lang=lang, variant=variant, today=today, root=root, lifetime=lifetime)
