"""Stack structure screening: rods in bending, stack and board first modes, board response to random vibration.

Model
-----
A stack of ``n`` stations (boards) of equal mass on four M3 rods, pitch ``p``, held at both ends by the end
adapters; span ``L = (n + 1) p``. The stations load the rods as a uniform line load.

* Rod bending under a lateral quasi-static load ``a`` (in g): ``M = n m a g L / 8`` for a simply supported
  span. Two stiffness models bound the answer: *rods only* (the four rods bend on their own axes) and
  *rods with spacers* (the clamped aluminium spacers act with the rods, valid while the preload keeps the
  joints closed). No frame action between rods 80 mm apart is credited. Stress in the rod is
  ``M E_rod c / EI``; margin of safety ``sigma_y / (FoS sigma) - 1``.
* Rod tension under an axial load: stack weight times the load factor on four rods, against the M3 stress area.
* Stack first lateral mode, simply supported beam: ``f = (pi / 2) sqrt(EI / (mu L^4))``, ``mu = n m / L``.
* Board first mode: a rectangular plate on four corner point supports,
  ``f = k / (2 pi a b) sqrt(D / (rho h))``, with the station mass spread evenly over the board.
  This is a lower bound: the stack connector and the components stiffen a real board.
* Board response at its first mode from Miles' equation, ``g_rms = sqrt(pi/2 f Q ASD(f))``; three-sigma
  deflection ``3 g_rms g / (2 pi f)^2`` against Steinberg's allowable for a reference component.
"""

from __future__ import annotations

import numpy as np

from . import providers
from .common import G0, AnalysisResult, Assumption, Axis, Check, Envelope, OutsideGrid, build_envelope, conf, data_root, inputs, read_yaml, val
from .i18n import t

ID = "structure"
SPECTRA = ["platform-envelope", "spacex-qualification", "gevs-workmanship"]
MODELS = ["rods_only", "rods_with_spacers"]


def spectra(root=None) -> dict[str, list]:
    env = providers.load("platform-envelope", root)["environments"]["random"]["psd_g2_hz"]
    spx = providers.load("spacex-rpug", root)
    qual_db = spx["verification"]["tests"]["random"]["qualification"]["margin_db"]
    work = providers.load("standards", root)["standards"]["gevs"]["random_workmanship"]["psd_g2_hz"]
    return {"platform-envelope": env, "spacex-qualification": providers.psd_scaled(spx["environments"]["random"]["psd_g2_hz"], qual_db),
            "gevs-workmanship": work}


def section_stiffness_nm2(model: str, root=None) -> float:
    """Bending stiffness EI of the four rods, alone or with their spacers."""
    d = inputs("structure", root)
    dr = val(d["rod"]["diameter_mm"]) / 1000.0
    ei = 4.0 * val(d["rod"]["modulus_gpa"]) * 1e9 * np.pi * dr**4 / 64.0
    if model == "rods_with_spacers":
        do, di = val(d["spacer"]["outer_mm"]) / 1000.0, val(d["spacer"]["bore_mm"]) / 1000.0
        ei += 4.0 * val(d["spacer"]["modulus_gpa"]) * 1e9 * np.pi * (do**4 - di**4) / 64.0
    elif model != "rods_only":
        raise ValueError(model)
    return float(ei)


def pitch_mm(root=None) -> float:
    """Board pitch, read from the backbone profile GC-A (``data/profiles/gc-a.yaml``), its only source."""
    node = read_yaml(data_root(root) / "data" / "profiles" / "gc-a.yaml")["board_pitch"]
    if node.get("value") is None:
        raise ValueError("data/profiles/gc-a.yaml: board_pitch is undecided; define it in the profile")
    return float(node["value"])


def stack_mode_target_hz(root=None) -> float:
    """First-mode target of the stack, read from the mechanical loads file (``data/mech/loads.yaml``), its only source."""
    return float(val(read_yaml(data_root(root) / "data" / "mech" / "loads.yaml")["targets"]["stack_lateral_first_mode_hz"]))


def span_m(stations, root=None) -> np.ndarray:
    return (np.asarray(stations, dtype=float) + 1.0) * pitch_mm(root) / 1000.0


def rod_bending_stress_pa(stations, mass_kg, load_g, model: str, root=None) -> np.ndarray:
    d = inputs("structure", root)
    L = span_m(stations, root)
    moment = np.asarray(stations, dtype=float) * np.asarray(mass_kg, dtype=float) * np.asarray(load_g, dtype=float) * G0 * L / 8.0
    c = val(d["rod"]["diameter_mm"]) / 2000.0
    return moment * val(d["rod"]["modulus_gpa"]) * 1e9 * c / section_stiffness_nm2(model, root)


def stack_mode_hz(stations, mass_kg, model: str, root=None) -> np.ndarray:
    L = span_m(stations, root)
    mu = np.asarray(stations, dtype=float) * np.asarray(mass_kg, dtype=float) / L
    return np.pi / 2.0 * np.sqrt(section_stiffness_nm2(model, root) / (mu * L**4))


def board_mode_hz(mass_kg, root=None) -> np.ndarray:
    b = inputs("structure", root)["board"]
    h = val(b["thickness_mm"]) / 1000.0
    D = val(b["modulus_gpa"]) * 1e9 * h**3 / (12.0 * (1.0 - val(b["poisson"]) ** 2))
    ox, oy = (v / 1000.0 for v in val(b["outline_mm"]))
    sx, sy = (v / 1000.0 for v in val(b["hole_span_mm"]))
    bare = val(b["density_kg_m3"]) * h * ox * oy
    areal = np.maximum(np.asarray(mass_kg, dtype=float), bare) / (ox * oy)
    return val(b["corner_plate_coefficient"]) / (2.0 * np.pi * sx * sy) * np.sqrt(D / areal)


def bare_board_mass_kg(root=None) -> float:
    b = inputs("structure", root)["board"]
    ox, oy = (v / 1000.0 for v in val(b["outline_mm"]))
    return float(val(b["density_kg_m3"]) * val(b["thickness_mm"]) / 1000.0 * ox * oy)


def steinberg_allowable_mm(root=None) -> float:
    """Allowable three-sigma board deflection for the reference component (Steinberg, inches converted)."""
    d = inputs("structure", root)
    ref = d["steinberg"]["reference_component"]
    B = max(val(d["board"]["outline_mm"])) / 25.4
    h = val(d["board"]["thickness_mm"]) / 25.4
    L = ref["length_mm"] / 25.4
    return float(0.00022 * B / (ref["constant_c"] * h * ref["position_r"] * np.sqrt(L)) * 25.4)


def deflection_3sigma_mm(frequency_hz, grms) -> np.ndarray:
    return 3.0 * np.asarray(grms) * G0 / (2.0 * np.pi * np.asarray(frequency_hz, dtype=float)) ** 2 * 1000.0


def assumptions(root=None) -> list[dict]:
    d = inputs("structure", root)
    env = providers.load("platform-envelope", root)
    items = [
        Assumption("span", pitch_mm(root), "mm", "confirmed", "data/profiles/gc-a.yaml, board_pitch"),
        Assumption("simply_supported", confidence="assumed"),
        Assumption("two_models", confidence="assumed"),
        Assumption("rod", {"diameter_mm": val(d["rod"]["diameter_mm"]), "yield_mpa": val(d["rod"]["yield_mpa"]), "modulus_gpa": val(d["rod"]["modulus_gpa"])}, "", "assumed"),
        Assumption("spacer", {"outer_mm": val(d["spacer"]["outer_mm"]), "bore_mm": val(d["spacer"]["bore_mm"]), "modulus_gpa": val(d["spacer"]["modulus_gpa"])}, "", "assumed"),
        Assumption("safety_factors", {"yield": d["safety_factors"]["yield"], "ultimate": d["safety_factors"]["ultimate"]}, "", d["safety_factors"]["confidence"], d["safety_factors"]["source"]["title"]),
        Assumption("board", {"modulus_gpa": val(d["board"]["modulus_gpa"]), "thickness_mm": val(d["board"]["thickness_mm"]), "coefficient": val(d["board"]["corner_plate_coefficient"])}, "", "assumed"),
        Assumption("board_lower_bound", confidence="second_hand", source="Brummitt, Cal Poly 2010 (research note 10 section A6.1): bare board 397.5 Hz, populated about 270 Hz, in test"),
        Assumption("q", val(d["board"]["amplification_q"]), "", conf(d["board"]["amplification_q"]), d["board"]["amplification_q"]["source"]["title"]),
        Assumption("steinberg", d["steinberg"]["reference_component"], "", d["steinberg"]["confidence"], d["steinberg"]["source"]["title"]),
        Assumption("envelope_spectrum", env["environments"]["random"]["psd_g2_hz"], "g2/Hz", env["provenance"]["confidence"], env["provenance"]["source"]["title"]),
        Assumption("quasi_static", env["environments"]["quasi_static"]["any_axis_g"], "g", env["provenance"]["confidence"], env["provenance"]["source"]["title"]),
        Assumption("frequency_targets", {"spacex_min_hz": providers.load("spacex-rpug", root)["environments"]["natural_frequency_min_hz"]["value"],
                                         "deployer_hz": env["environments"]["natural_frequency_min_hz"]["value"],
                                         "stack_target_hz": stack_mode_target_hz(root)}, "Hz", "assumed"),
    ]
    return [a.as_dict(t.both(f"assume.structure.{a.id}")) for a in items]


def run_grid(root=None) -> dict:
    d = inputs("structure", root)
    stations = [float(x) for x in d["axes"]["stations"]]
    masses_g = list(d["axes"]["mass_per_station_g"])
    loads = list(d["axes"]["load_g"])
    N, M, A = np.meshgrid(stations, np.array(masses_g) / 1000.0, loads, indexing="ij")
    fy = val(d["rod"]["yield_mpa"]) * 1e6
    fos = d["safety_factors"]["yield"]
    mos = np.stack([fy / (fos * rod_bending_stress_pa(N, M, A, m, root)) - 1.0 for m in MODELS])
    N2, M2 = np.meshgrid(stations, np.array(masses_g) / 1000.0, indexing="ij")
    modes = np.stack([stack_mode_hz(N2, M2, m, root) for m in MODELS])
    # axial: all stations on four rods in tension
    N3, M3, A3 = N, M, A
    tension = N3 * M3 * A3 * G0 / 4.0
    mos_axial = fy * val(d["rod"]["stress_area_mm2"]) * 1e-6 / (fos * tension) - 1.0
    f_board = board_mode_hz(np.array(masses_g) / 1000.0, root)
    q = val(d["board"]["amplification_q"])
    sp = spectra(root)
    grms = np.stack([providers.miles_grms(f_board, q, providers.psd_at(sp[s], f_board)) for s in SPECTRA])
    defl = deflection_3sigma_mm(f_board, grms)
    allow = steinberg_allowable_mm(root)
    tables = {
        "rod_bending_mos": {"axes": ["stiffness_model", "stations", "mass_per_station_g", "load_g"], "unit": "1", "description": t.both("table.structure.rod_bending_mos"), "values": mos},
        "rod_tension_mos": {"axes": ["stations", "mass_per_station_g", "load_g"], "unit": "1", "description": t.both("table.structure.rod_tension_mos"), "values": mos_axial},
        "stack_mode_hz": {"axes": ["stiffness_model", "stations", "mass_per_station_g"], "unit": "Hz", "description": t.both("table.structure.stack_mode_hz"), "values": modes},
        "board_mode_hz": {"axes": ["mass_per_station_g"], "unit": "Hz", "description": t.both("table.structure.board_mode_hz"), "values": f_board},
        "board_response_grms": {"axes": ["spectrum", "mass_per_station_g"], "unit": "g", "description": t.both("table.structure.board_response_grms"), "values": grms},
        "board_deflection_3sigma_mm": {"axes": ["spectrum", "mass_per_station_g"], "unit": "mm", "description": t.both("table.structure.board_deflection_3sigma_mm"), "values": defl},
        "board_deflection_margin": {"axes": ["spectrum", "mass_per_station_g"], "unit": "1", "description": t.both("table.structure.board_deflection_margin"), "values": allow / defl - 1.0},
    }
    axes = [Axis("stiffness_model", MODELS), Axis("stations", stations), Axis("mass_per_station_g", masses_g, "g"), Axis("load_g", loads, "g"),
            Axis("spectrum", SPECTRA)]
    doc = build_envelope(ID, t.both("title.structure"), t.both("model.structure"), axes, tables, assumptions(root), __name__,
                         second_check=t.both("second_check.structure"))
    doc["constants"] = {"steinberg_allowable_mm": round(allow, 4), "bare_board_mass_g": round(1000 * bare_board_mass_kg(root), 1)}
    return doc


def lookup(design, root=None) -> AnalysisResult:
    """Screen each stack of the design: rods under the envelope quasi-static load, stack and board modes."""
    res = AnalysisResult(ID)
    env = Envelope.load(ID, root)
    penv = providers.load("platform-envelope", root)["environments"]
    load = float(design.stack_options.get("load_g", penv["quasi_static"]["any_axis_g"]))
    f_min = providers.load("spacex-rpug", root)["environments"]["natural_frequency_min_hz"]["value"]
    f_target = stack_mode_target_hz(root)
    stacks = design.stacks()
    if not stacks:
        res.need("need.structure_no_stack")
        return res
    res.values["load_g"] = load
    res.values["stacks"] = {}
    for name, parts in stacks.items():
        n = len(parts)
        params = {"stack": name, "stations": n}
        masses = [p.mass.value for p in parts]
        unknown = [p.designator for p in parts if p.mass.value is None]
        if unknown:
            res.checks.append(Check("check.structure.stack", status="unknown", params=dict(params, items=", ".join(unknown)), note_key="note.structure.no_mass"))
            res.need("need.structure_mass", stack=name, items=", ".join(unknown))
            continue
        m = max(masses)
        grid_m = env.axes["mass_per_station_g"].values
        m_used = max(m, grid_m[0])
        params.update(mass=round(m, 0))
        try:
            coords = dict(stations=float(n), mass_per_station_g=m_used)
            mos = {model: env.lookup("rod_bending_mos", stiffness_model=model, load_g=load, **coords) for model in MODELS}
            mode = {model: env.lookup("stack_mode_hz", stiffness_model=model, **coords) for model in MODELS}
            tension = env.lookup("rod_tension_mos", load_g=load, **coords)
            f_board = env.lookup("board_mode_hz", mass_per_station_g=m_used)
            defl = {s: env.lookup("board_deflection_margin", spectrum=s, mass_per_station_g=m_used) for s in SPECTRA}
        except OutsideGrid as exc:
            res.add_outside(exc)
            res.checks.append(Check("check.structure.stack", status="needs_analysis", params=params))
            res.need("need.structure_outside", stack=name, axis=exc.axis, value=str(exc.value))
            continue
        res.values["stacks"][name] = {"stations": n, "mass_per_station_g": m, "rod_bending_mos": mos, "stack_mode_hz": mode,
                                      "rod_tension_mos": tension, "board_mode_hz": f_board, "board_deflection_margin": defl}
        lo, hi = mos["rods_only"], mos["rods_with_spacers"]
        status = "ok" if lo >= 0 else ("low" if hi >= 0 else "fail")
        res.checks.append(Check("check.structure.rod_bending", lo, "", limit=0.0, margin=lo, status=status, confidence="assumed",
                                params=dict(params, load=load, with_spacers=round(hi, 2))))
        res.checks.append(Check("check.structure.rod_tension", tension, "", limit=0.0, margin=tension, status="ok" if tension >= 0 else "fail",
                                confidence="assumed", params=dict(params, load=load)))
        f_lo, f_hi = mode["rods_only"], mode["rods_with_spacers"]
        status = "ok" if f_lo >= f_target else ("low" if f_hi >= f_min else "fail")
        res.checks.append(Check("check.structure.stack_mode", f_hi, "Hz", limit=f_target, margin=f_hi - f_target, margin_unit="Hz", status=status,
                                confidence="assumed", params=dict(params, rods_only=round(f_lo, 0), minimum=f_min)))
        if status != "ok":
            res.need("need.structure_mid_tie", stack=name, mode=round(f_lo), with_spacers=round(f_hi), target=round(f_target))
        res.checks.append(Check("check.structure.board_mode", f_board, "Hz", status="ok", confidence="assumed", params=params, note_key="note.structure.board_lower_bound"))
        dm = defl["platform-envelope"]
        # the board model is a lower bound on frequency, so a negative margin calls for a test or an analysis, not a rejection
        status = "ok" if dm >= 0 else "needs_analysis"
        res.checks.append(Check("check.structure.board_deflection", dm, "", limit=0.0, margin=dm, status=status, confidence="assumed",
                                params=dict(params, spacex=round(defl["spacex-qualification"], 2), workmanship=round(defl["gevs-workmanship"], 2))))
        if dm < 0:
            res.need("need.structure_board", stack=name)
    return res
