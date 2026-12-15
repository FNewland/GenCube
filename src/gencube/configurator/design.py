"""The configurator: from a MissionProject and the catalogue to a checked design report.

``configure()`` returns a :class:`Design`. Its ``report`` is a plain mapping (schema
``gencube.design/1``) in which every text is held in English and French, so that the YAML
report is language-neutral and the Markdown report is rendered from it in either language.

Working assumptions (board pitch while the profile leaves it undecided, adapter height,
end allowance, adapter mass, harness allowance, where units sit for the centre-of-gravity
estimate) are parameters, and each one is written into the report with its value.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..core import Catalogue, GencubeError, MissionProject, apply_options, check_boards, design_completeness, proposal_to_build
from ..core.adapter import HarnessBreakout
from ..core.check import ERROR, INFO, RAIL_FUNCTIONS, WARNING, StackCheckResult, supply_state
from ..core.completeness import STACK_CHECK_GROUPS, format_upload, part_status
from ..core.io import dump_model, read_yaml
from ..core.part import PartRecord, stack_pin_names
from ..core.values import Range, local
from ..core.vocab import (
    AdapterBlank, BusType, Category, Confidence, DataGroup, ExportStatus, Fitted, GroundingClass, GroupState,
    PortClass, SignalFunction as F, ThermalClass, function_class,
)
from .formfactor import FormFactor, load_form_factor, number
from .text import both, fmt, t

DESIGN_SCHEMA = "gencube.design/1"
BOARD_THICKNESS_MM = 1.6

#: Stack order proposed when the mission gives no positions: power at the reference end, computer next, radios at the far end.
ORDER_RANK = [
    Category.battery, Category.eps, Category.obc, Category.adcs_integrated, Category.magnetorquer, Category.reaction_wheel,
    Category.magnetometer, Category.gnss, Category.carrier_board, Category.payload_processor, Category.camera, Category.custom,
    Category.uhf_radio, Category.sband_tx, Category.xband_tx,
]
#: Radios: the units an antenna's coaxial cable can end at.
RADIO_CATEGORIES = (Category.uhf_radio, Category.sband_tx, Category.xband_tx)
#: Categories the export ruling of the build brief names.
EXPORT_WATCH = {Category.propulsion: "propulsion", Category.gnss: "gnss", Category.star_tracker: "star_tracker"}
#: Port class taken for a unit outside the stack when its record names no port: by bus type first, then by category.
BUS_PORT_CLASS = {
    BusType.i2c: PortClass.P1, BusType.rs422: PortClass.P2, BusType.rs485: PortClass.P2, BusType.can: PortClass.P3,
    BusType.analogue: PortClass.P5, BusType.lvds: PortClass.P8, BusType.spacewire: PortClass.P8, BusType.ethernet: PortClass.P8,
    BusType.spi: PortClass.P8,
}
CATEGORY_PORT_CLASS = {
    Category.sun_sensor: PortClass.P5, Category.magnetometer: PortClass.P2, Category.reaction_wheel: PortClass.P3,
    Category.gnss: PortClass.P4, Category.magnetorquer: PortClass.P6, Category.star_tracker: PortClass.P2,
    Category.propulsion: PortClass.P9, Category.antenna_release: PortClass.P10, Category.deployable: PortClass.P10,
    Category.camera: PortClass.P8, Category.payload_processor: PortClass.P8, Category.adcs_integrated: PortClass.P3,
    Category.sband_tx: PortClass.P3, Category.xband_tx: PortClass.P3, Category.uhf_radio: PortClass.P3,
}
#: Port class a blocked board pin can be brought out as.
FUNCTION_PORT_CLASS = {
    F.I2C_A_SDA: PortClass.P1, F.I2C_A_SCL: PortClass.P1, F.I2C_B_SDA: PortClass.P1, F.I2C_B_SCL: PortClass.P1,
    F.RS4XX: PortClass.P2, F.CAN_A_L: PortClass.P3, F.CAN_A_H: PortClass.P3, F.CAN_B_L: PortClass.P3, F.CAN_B_H: PortClass.P3,
    F.CAN_A_UNSPEC: PortClass.P3, F.UART_TX: PortClass.P4, F.UART_RX: PortClass.P4, F.PPS: PortClass.P4, F.ANALOG: PortClass.P5,
    F.HS_DATA: PortClass.P8, F.SPI_SCK: PortClass.P8, F.SPI_MOSI: PortClass.P8, F.SPI_MISO: PortClass.P8, F.SPI_CS: PortClass.P8,
    F.SW_OUT: PortClass.P10,
}
POWER_SIDE_CLASSES = {PortClass.P6, PortClass.P9, PortClass.P10}
NO_HARNESS = {Category.mechanical_adapter, Category.structure, Category.reference_backbone}
BATTERY_CLASSES = {"2S": (6.0, 8.4), "4S": (12.0, 16.8)}
THERMAL_RANK = {ThermalClass.T0: 0, ThermalClass.T1: 1, ThermalClass.T2: 2}
I2C_RESERVED = set(range(0x00, 0x08)) | set(range(0x78, 0x80))


@dataclass
class Parameters:
    """Working assumptions of one configurator run. Each is written into the report."""

    pitch_mm: float | None = None          # board pitch; None takes the profile value, or its first candidate while undecided
    adapter_height_mm: float | None = None # height an in-stack adapter adds under its board; None reads the hardware design (gencube hw height)
    end_allowance_mm: float = 20.0         # rail length not usable inside: rail stand-offs, end frames, panels (both ends together)
    adapter_mass_g: float = 25.0           # mass of one built adapter
    harness_fraction: float = 0.05         # harness and fasteners as a fraction of the listed mass
    battery_class: str | None = None       # GC-B battery class while the profile leaves it undecided: 2S or 4S
    dispenser: str | None = None           # dispenser key of the form-factor table to check against; None checks every one
    reorder: bool = False                  # use the proposed stack order even when the mission gives positions
    t2_faces_u: float = 1.0                # radiating face area counted per T2 unit, in 1U faces


@dataclass
class Note:
    """One finding of the configurator. The text is ``note.<code>`` of the catalogue."""

    code: str
    severity: str
    params: dict = field(default_factory=dict)
    section: str = "general"
    part: str | None = None

    def text(self, lang: str = "en") -> str:
        params = {k: fmt(v, lang, 2 if abs(v) < 10 else 1) if isinstance(v, float) else v for k, v in self.params.items()}
        # a parameter given as name_en and name_fr is offered to the text as {name} in the language asked for
        for key in [k for k in params if k.endswith("_en")]:
            params[key[:-3]] = params.get(f"{key[:-3]}_{lang}", params[key])
        return t(f"note.{self.code}", lang, **params)

    def as_dict(self) -> dict:
        out = {"code": self.code, "severity": self.severity, "section": self.section, "text": {lang: self.text(lang) for lang in ("en", "fr")}}
        if self.part:
            out["part"] = self.part
        return out


@dataclass
class Unit:
    """A selected part, resolved."""

    designator: str
    part_id: str
    sel: Any
    part: PartRecord | None = None
    held: dict[str, str] = field(default_factory=dict)   # data group -> public | private | none
    open_options: list[str] = field(default_factory=list)
    private: bool = False

    @property
    def quantity(self) -> int:
        return self.sel.quantity or 1


@dataclass
class Design:
    mission: MissionProject
    report: dict
    notes: list[Note]
    builds: dict[str, Any]                      # designator -> AdapterBuild
    checks: dict[str, StackCheckResult]         # stack name -> core check result

    @property
    def complete(self) -> bool:
        return self.report["completeness"]["status"] == "complete"

    @property
    def errors(self) -> list[Note]:
        return [n for n in self.notes if n.severity == ERROR]


def _val(value):
    return None if value is None else value.value


def _conf(value) -> str:
    return str(value.confidence) if value is not None and value.confidence is not None else "unknown"


def _hexaddr(value) -> str:
    return f"0x{value:02X}" if isinstance(value, int) else str(value)


class _Run:
    """State of one configurator run."""

    def __init__(self, cat: Catalogue, mission: MissionProject, params: Parameters):
        self.cat, self.mission, self.p = cat, mission, params
        self.notes: list[Note] = []
        self.needs: list[dict] = []    # configurator-level "define or upload" items
        self.units: list[Unit] = []
        self.report: dict = {}
        self.builds: dict[str, Any] = {}
        self.checks: dict[str, StackCheckResult] = {}
        self.assumptions: list[dict] = []

    # -- helpers -------------------------------------------------------------
    def note(self, code: str, severity: str, section: str, who: str | None = None, **params) -> None:
        self.notes.append(Note(code, severity, params, section, who))

    def need(self, unit: Unit, item: str) -> None:
        entry = {"designator": unit.designator, "part": unit.part_id, "item": item}
        if entry not in self.needs:
            self.needs.append(entry)

    def assume(self, key: str, value, unit: str | None = None, **params) -> None:
        self.assumptions.append({"key": key, "value": value, **({"unit": unit} if unit else {}), "confidence": "assumed",
                                 "text": {lang: t(f"assumption.{key}", lang, value=fmt(float(value), lang, 1) if isinstance(value, (int, float)) else value, **params) for lang in ("en", "fr")}})

    def unit(self, designator: str) -> Unit | None:
        return next((u for u in self.units if u.designator == designator), None)

    def first(self, *categories: Category) -> Unit | None:
        for category in categories:
            for u in self.units:
                if u.part is not None and u.part.category == category:
                    return u
        return None

    @staticmethod
    def confidence(unit: Unit, value) -> str:
        """Confidence of a value of a part record: its own, or the record default."""
        own = getattr(value, "confidence", None)
        return str(own or unit.part.provenance.confidence or "unknown")

    # -- 1. parts ------------------------------------------------------------
    def resolve(self) -> None:
        rows = []
        for sel in self.mission.parts:
            unit = Unit(sel.designator, sel.part, sel)
            self.units.append(unit)
            row: dict[str, Any] = {"designator": sel.designator, "part": sel.part, "quantity": unit.quantity, "options": dict(sel.options)}
            try:
                loaded = self.cat.load("part", sel.part)
                unit.part = apply_options(loaded.model, sel.options)
            except GencubeError as exc:
                self.note("part_error", ERROR, "parts", sel.designator, designator=sel.designator, part=sel.part, detail_en=exc.message("en"), detail_fr=exc.message("fr"))
                row["error"] = {lang: exc.message(lang) for lang in ("en", "fr")}
                rows.append(row)
                continue
            part = unit.part
            unit.private = loaded.has_private
            status = part_status(self.cat, sel.part)
            unit.held = {str(g.group): g.held_in for g in status.groups}
            unit.open_options = [name for name, option in part.options.items() if name not in sel.options and option.default is None]
            for name in unit.open_options:
                self.note("option_open", WARNING, "parts", sel.designator, designator=sel.designator, option=name, choices=", ".join(part.options[name].choices))
            defaults = {name: option.default for name, option in part.options.items() if name not in sel.options and option.default is not None}
            row.update(
                vendor=part.identity.vendor, model=part.identity.model, category=str(part.category),
                **({"variant": part.identity.variant} if part.identity.variant else {}),
                **({"revision": part.identity.revision} if part.identity.revision else {}),
                options_defaulted=defaults, options_open=unit.open_options,
                placement={"stack": sel.stack, "position": sel.position} if sel.stack else {"slot": sel.slot},
                tiers={"public_record": loaded.has_public, "private_data": loaded.has_private, "groups": unit.held},
                open_hardware=part.open_hardware,
            )
            rows.append(row)
        self.report["parts"] = rows

    # -- 2. stacks and slots ---------------------------------------------------
    def pitch(self) -> float:
        profile = self.profile
        if self.p.pitch_mm is not None:
            pitch, basis = float(self.p.pitch_mm), "parameter"
        elif profile.board_pitch.value is not None:
            pitch, basis = float(profile.board_pitch.value), "profile"
        else:
            pitch, basis = float(profile.board_pitch.candidates[0]) if profile.board_pitch.candidates else 15.0, "assumed"
            self.note("pitch_undecided", WARNING, "stack", pitch=pitch, candidates=", ".join(str(c) for c in profile.board_pitch.candidates))
        self.report["parameters"]["board_pitch_mm"] = {"value": pitch, "basis": basis, "profile_status": str(profile.board_pitch.status), "candidates": list(profile.board_pitch.candidates)}
        return pitch

    def slot_height(self, unit: Unit, pitch: float) -> tuple[int, str]:
        mech = unit.part.mechanical
        above, below, size = _val(mech.height_above_mm), _val(mech.height_below_mm), _val(mech.size_mm)
        if above is not None or below is not None:
            return max(1, math.ceil((BOARD_THICKNESS_MM + (above or 0) + (below or 0)) / pitch - 1e-9)), "heights"
        if isinstance(size, list) and len(size) == 3 and isinstance(size[2], (int, float)):
            return max(1, math.ceil(min(size) / pitch - 1e-9)), "outline"
        self.need(unit, "component_heights")
        return 1, "assumed"

    def plan_stacks(self) -> None:
        mission, pitch = self.mission, self.pitch()
        self.pitch_mm = pitch
        stacks: dict[str, list[Unit]] = {}
        for unit in self.units:
            if unit.sel.stack is not None and unit.part is not None:
                stacks.setdefault(unit.sel.stack, []).append(unit)
        plan = {}
        for name in sorted(stacks):
            members = stacks[name]
            proposed = sorted(members, key=lambda u: (ORDER_RANK.index(u.part.category) if u.part.category in ORDER_RANK else len(ORDER_RANK), u.designator))
            have_positions = all(u.sel.position is not None for u in members)
            given = sorted(members, key=lambda u: (u.sel.position if u.sel.position is not None else 10**6, u.designator))
            use_given = have_positions and not self.p.reorder
            order = given if use_given else proposed
            if use_given and [u.designator for u in given] != [u.designator for u in proposed]:
                self.note("order_differs", INFO, "stack", stack=name, given=", ".join(u.designator for u in given), proposed=", ".join(u.designator for u in proposed))
            if not have_positions:
                self.note("order_proposed", INFO, "stack", stack=name, proposed=", ".join(u.designator for u in proposed))
            stacks[name] = order
            plan[name] = {"order_used": "mission" if use_given else "proposed", "order": [u.designator for u in order], "proposed_order": [u.designator for u in proposed]}
        self.stacks = stacks
        self.stack_plan = plan
        if mission.profile and self.profile.architecture == "stack" and len(stacks) > 1:
            self.note("several_stacks_gc_a", ERROR, "stack", profile=self.profile.id, stacks=", ".join(sorted(stacks)))
        if self.profile.architecture == "linked_stacks" and len(stacks) < 2:
            self.note("single_stack_gc_b", WARNING, "stack", profile=self.profile.id)

    def finish_slots(self) -> None:
        """Slot plan with heights; needs the adapter proposals, so it runs after the stack check."""
        pitch = self.pitch_mm
        ff = self.form_factor
        rail = number(ff.cds.rail_length_mm)
        section = number(ff.cds.cross_section_mm)
        if rail is None:  # custom size: take the dispenser's rail length
            for key, disp in ff.dispensers.items():
                if (self.p.dispenser in (None, key)) and isinstance(number(disp.rail_length_mm), (int, float)):
                    rail = number(disp.rail_length_mm)
                    self.note("rail_from_dispenser", INFO, "stack", dispenser=key, rail=float(rail))
                    break
        self.rail_mm, self.section_mm = rail, section
        internal = None if rail is None else rail - self.p.end_allowance_mm
        self.assume("end_allowance", self.p.end_allowance_mm, "mm")
        if self.p.adapter_height_mm is not None:
            adapter_height, adapter_basis = float(self.p.adapter_height_mm), "parameter"
            self.assume("adapter_height_parameter", adapter_height, "mm")
        else:
            from ..hw.layout import adapter_height_mm as hw_adapter_height   # the hardware design is the source of this value

            adapter_height, known = hw_adapter_height("load_board", pitch)
            adapter_basis = "hardware" if known else "hardware_estimate"
            self.assume("adapter_height", adapter_height, "mm")
        from ..mech.pitch import stack_layout   # one function gives the stack length here and in the mechanical check

        columns = self.columns()
        self.report["parameters"].update(
            adapter_height_mm={"value": adapter_height, "basis": adapter_basis},
            end_allowance_mm={"value": self.p.end_allowance_mm, "basis": "assumed"},
        )
        z_lo = None if rail is None else -rail / 2 + self.p.end_allowance_mm / 2
        used_in_column: dict[int, float] = {i: 0.0 for i in range(len(columns))}
        self.positions: dict[str, tuple[float, float, float] | None] = {}
        for index, name in enumerate(sorted(self.stacks)):
            column = index % len(columns)
            x, y = columns[column]
            slots, sized = [], []
            for unit in self.stacks[name]:
                n, basis = self.slot_height(unit, pitch)
                build = self.builds.get(unit.designator)
                adapter = adapter_height if build is not None and build.blank != AdapterBlank.none else 0.0
                sized.append((unit, n, basis, build, adapter))
            # board undersides above the inner face of the lower end adapter, and the length between the end adapters
            board_z, height = stack_layout([(n, adapter) for _, n, _, _, adapter in sized], pitch)
            for position, ((unit, n, basis, build, adapter), z) in enumerate(zip(sized, board_z), 1):
                h = n * pitch + adapter
                start = used_in_column[column] + z - adapter
                if z_lo is not None:
                    self.positions[unit.designator] = (x, y, z_lo + start + h / 2)
                slots.append({
                    "position": position, "designator": unit.designator, "part": unit.part_id, "pitches": n, "height_basis": basis,
                    "adapter": str(build.blank) if build is not None else "none", "adapter_height_mm": adapter, "height_mm": round(h, 2),
                    "from_reference_end_mm": round(start, 2),
                })
            used_in_column[column] += height
            self.stack_plan[name].update(column=column, column_centre_mm=[x, y], slots=slots, height_mm=height)
        # payload and height budget
        payload = self.mission.payload
        payload_z = None
        if payload is not None and payload.part is None:
            volume = _val(payload.volume_mm)
            if volume is None and self.contract is not None:
                volume = _val(self.contract.volume_mm)
                if volume is not None:
                    self.note("payload_volume_from_contract", INFO, "stack", contract=self.contract.id)
            if isinstance(volume, list) and len(volume) == 3:
                payload_z = float(volume[2])
        budget = {"rail_length_mm": rail, "internal_length_mm": internal, "payload_length_mm": payload_z, "columns": []}
        self.payload_position = None
        if internal is not None:
            free = {i: internal - used for i, used in used_in_column.items()}
            target = max(free, key=lambda i: free[i])
            if payload_z is not None:
                x, y = columns[target]
                self.payload_position = (x, y, rail / 2 - self.p.end_allowance_mm / 2 - payload_z / 2)
            for i, used in used_in_column.items():
                extra = payload_z if (payload_z is not None and i == target) else 0.0
                margin = internal - used - extra
                budget["columns"].append({"column": i, "stacks_mm": round(used, 2), "payload_mm": extra, "margin_mm": round(margin, 2), "fits": margin >= 0})
                if margin < 0:
                    self.note("height_over", ERROR, "stack", column=i, used=float(used + extra), internal=float(internal), over=float(-margin))
            if all(c["fits"] for c in budget["columns"]):
                self.note("height_ok", INFO, "stack", used=float(max(c["stacks_mm"] + c["payload_mm"] for c in budget["columns"])), internal=float(internal))
        else:
            self.note("no_rail_length", WARNING, "stack", size=str(self.mission.size))
        self.report["stacks"] = self.stack_plan
        self.report["height_budget"] = budget

    def columns(self) -> list[tuple[float, float]]:
        """Centres of the stack columns across the rails. One column for 1U to 4U; bays of a 3U cross-section above."""
        section = number(self.form_factor.cds.cross_section_mm) or [100.0, 100.0]
        nx = 2 if section[0] > 150 else 1
        ny = 2 if section[1] > 150 else 1
        xs = [(-section[0] / 4, section[0] / 4)[i] for i in range(nx)] if nx == 2 else [0.0]
        ys = [(-section[1] / 4, section[1] / 4)[i] for i in range(ny)] if ny == 2 else [0.0]
        return [(x, y) for y in ys for x in xs]

    # -- 3. stack check and adapters ------------------------------------------
    def check_and_adapt(self) -> None:
        profile = self.profile
        checks, adapters = {}, []
        bus_codes = ("pullups_", "terminators_", "i2c_clash", "can_id_clash", "i2c_address_unknown", "can_id_unknown", "ground_")
        for name, members in self.stacks.items():
            boards = [(u.designator, u.part) for u in members]
            completeness = design_completeness(self.cat, [u.part_id for u in members], STACK_CHECK_GROUPS)
            result = check_boards(profile, boards, completeness)
            self.checks[name] = result
            counts: dict[str, int] = {}
            for pin_report in result.pins.values():
                counts[pin_report.state] = counts.get(pin_report.state, 0) + 1
            shown = [f for f in result.findings if not f.code.startswith(bus_codes) and f.code not in ("incomplete", "bus_not_in_profile")]
            checks[name] = {
                "boards": result.boards, "pin_states": counts,
                "findings": [{"code": f.code, "severity": f.severity, **({"pin": f.pin} if f.pin else {}), "boards": list(f.parts), "text": {lang: f.message(lang) for lang in ("en", "fr")}} for f in shown],
            }
            raw_errors = [f for f in shown if f.severity == ERROR]
            for unit in members:
                proposal = result.adapters[unit.designator]
                entry: dict[str, Any] = {"designator": unit.designator, "part": unit.part_id, "stack": name, "blank": str(proposal.blank)}
                if not unit.part.stack.pins:
                    entry["status"] = "no_pin_table" if unit.part.stack.type in ("PC104-H1H2", "unknown") else "not_a_stack_board"
                    if entry["status"] == "no_pin_table":
                        self.need(unit, "stack_pin_table")
                        self.note("adapter_unknown", WARNING, "adapters", unit.designator, designator=unit.designator)
                    adapters.append(entry)
                    continue
                build = proposal_to_build(proposal, profile, dict(unit.sel.options))
                build = self.complete_build(unit, proposal, build)
                self.builds[unit.designator] = build
                # the board must get a supply from the backbone through this build (or straight, when no adapter is needed)
                on_rail = [m.board_pin for m in build.mapping if m.function in RAIL_FUNCTIONS]
                supply, supply_pins = supply_state(unit.part, on_rail)
                if supply not in ("powered", "source"):
                    entry["supply"] = {"state": supply, "pins": supply_pins}
                    names = ", ".join(f"{p} ({unit.part.stack.pins[p].vendor_name})" if unit.part.stack.pins[p].vendor_name else p for p in supply_pins)
                    if supply == "open_rail":
                        self.note("board_unpowered", ERROR, "adapters", unit.designator, designator=unit.designator, pins=names)
                    elif supply == "open_unidentified":
                        self.need(unit, "supply_rail")
                        self.note("board_supply_undefined", WARNING, "adapters", unit.designator, designator=unit.designator, pins=names)
                    elif supply == "no_supply_pin":
                        self.need(unit, "supply_pins")
                        self.note("board_supply_unknown", WARNING, "adapters", unit.designator, designator=unit.designator)
                entry.update(
                    status="proposed" if proposal.blank != AdapterBlank.none else "none_needed",
                    build_id=build.id, mapped_pins=len(build.mapping), blocked_pins=len(build.blocked_pins),
                    hazard_pins=list(proposal.hazard_pins), confirm_pins=list(proposal.confirm_pins),
                    links=[{"link": m.link, "function": str(m.function), "backbone_pin": m.backbone_pin, "board_pin": m.board_pin} for m in build.mapping if m.link],
                    build=dump_model(build),
                    private_data=unit.private,
                )
                adapters.append(entry)
            # with every proposed adapter fitted, the raw conflicts are removed: say so once per stack
            if raw_errors:
                self.note("stack_conflicts_blocked", WARNING, "adapters", stack=name, count=len(raw_errors))
            for f in shown:
                if f.code in ("needs_confirmation", "needs_confirmation_pair"):
                    self.note("needs_confirmation", WARNING, "adapters", f.parts[0] if f.parts else None, text_en=f.message("en"), text_fr=f.message("fr"))
                if f.code == "two_rail_sources":
                    self.note("two_rail_sources", WARNING, "adapters", text_en=f.message("en"), text_fr=f.message("fr"))
        # boards that can share one build file
        groups: dict[tuple, list[str]] = {}
        from .families import signature

        for unit in self.units:
            build = self.builds.get(unit.designator)
            if build is not None and build.blank != AdapterBlank.none:
                groups.setdefault(signature(build), []).append(unit.designator)
        self.report["stack_checks"] = checks
        self.report["adapters"] = adapters
        self.report["adapter_builds_shared"] = [sorted(g) for g in groups.values() if len(g) > 1]

    def complete_build(self, unit: Unit, proposal, build):
        """Add harness breakouts and the checks before first power-on to a draft build."""
        part = unit.part
        wanted = {h.port_class for h in self.mission.harness if h.port_class and unit.designator in (h.from_.split(".")[0], h.to.split(".")[0])}
        by_class: dict[PortClass, list[str]] = {}
        available: dict[PortClass, list[str]] = {}
        for pin in proposal.blocked_pins:
            cls = FUNCTION_PORT_CLASS.get(part.stack.pins[pin].function)
            if cls is None or pin in proposal.remapped:
                continue
            (by_class if cls in wanted else available).setdefault(cls, []).append(pin)
        breakouts = [HarnessBreakout(port_class=cls, board_pins=pins, note="Proposed from the mission harness list.") for cls, pins in sorted(by_class.items(), key=lambda kv: int(kv[0][1:]))]
        inhibit_pins = [p for p in proposal.blocked_pins if part.stack.pins[p].function in (F.INH_RBF, F.INH_SEP, F.INH_KILL)]
        checks = list(build.checks_required)
        if proposal.blank != AdapterBlank.none:
            checks.append(both("check.rails_before_board"))
            if proposal.hazard_pins:
                checks.append(both("check.hazard_pins_open", pins=", ".join(proposal.hazard_pins)))
            if proposal.remapped:
                checks.append(both("check.links", links=", ".join(f"{p}->{b}" for p, b in proposal.remapped.items())))
        if any(part.stack.pins[p].function in (F.I2C_A_SDA, F.I2C_B_SDA) for p in proposal.mapped_pins):
            checks.append(both("check.i2c_pullups"))
        if any(part.stack.pins[p].function in (F.CAN_A_L, F.CAN_A_H, F.CAN_A_UNSPEC) for p in proposal.mapped_pins):
            checks.append(both("check.can_termination"))
        if part.grounding.grounding_class in (GroundingClass.unknown, GroundingClass.hard_tied):
            checks.append(both("check.grounding_measure"))
        if inhibit_pins:
            checks.append(both("check.inhibit_harness", pins=", ".join(inhibit_pins)))
        if breakouts:
            checks.append(both("check.breakouts"))
        # A board that has one bus on both pin pairs would tie the two backbone buses together.
        # Where a function is connected in its own place, the copy of it on the other bus instance's pins stays open.
        in_place = {m.function for m in build.mapping if part.stack.pins[m.board_pin].function == m.function}
        bridge = [m for m in build.mapping if part.stack.pins[m.board_pin].function != m.function and part.stack.pins[m.board_pin].function in in_place
                  and function_class(part.stack.pins[m.board_pin].function) == function_class(m.function)]
        mapping, blocked = list(build.mapping), list(build.blocked_pins)
        if bridge:
            mapping = [m for m in mapping if m not in bridge]
            blocked = sorted(set(blocked) | {m.board_pin for m in bridge}, key=stack_pin_names().index)
            self.note("bus_bridge_open", WARNING, "adapters", unit.designator, designator=unit.designator, pins=", ".join(m.board_pin for m in bridge))
            checks.append(both("check.bridge_open", pins=", ".join(m.board_pin for m in bridge)))
        build = build.model_copy(update={"harness_breakouts": breakouts, "checks_required": checks, "mapping": mapping, "blocked_pins": blocked})
        self.available_breakouts = getattr(self, "available_breakouts", {})
        self.available_breakouts[unit.designator] = {str(cls): pins for cls, pins in available.items()}
        return build

    # -- 4. buses --------------------------------------------------------------
    def bus_members(self, bus_type: BusType, instance: str) -> list[dict]:
        """Units on one backbone bus.

        A stack board with an adapter build is a member of the bus its connected pins reach: a board
        whose I2C pins sit on H1-21/23 joins I2C-B whatever its record calls the bus. A bus whose pins
        the adapter leaves open is not a member. Units outside the stacks join by harness.
        """
        other = "B" if instance == "A" else "A"
        members = []
        for unit in self.units:
            if unit.part is None:
                continue
            entries = [(i, b) for i, b in enumerate(unit.part.buses) if b.type == bus_type]
            in_stack = unit.sel.stack is not None and (unit.part.stack.type == "PC104-H1H2" or bool(unit.part.stack.pins))
            build = self.builds.get(unit.designator)
            if in_stack and build is not None:
                reach = set()
                for m in build.mapping:
                    name = str(m.function)
                    if name.startswith(f"{bus_type.value.upper()}_") and name[4 if bus_type == BusType.i2c else 4] in "AB":
                        reach.add(name.split("_")[1])
                if instance not in reach:
                    continue
                own = [(i, b) for i, b in entries if (b.instance or "A") == instance and b.connector in (None, "stack")]
                moved = [(i, b) for i, b in entries if (b.instance or "A") == other and b.connector in (None, "stack") and other not in reach]
                chosen = own or moved
                if chosen:
                    members.append({"unit": unit, "bus": chosen[0][1], "index": chosen[0][0], "via": "stack", "moved": not own})
                    if not own:
                        self.note("bus_instance_moved", INFO, "buses", unit.designator, designator=unit.designator, bus=f"{bus_type.value.upper()}-{instance}", recorded=f"{bus_type.value.upper()}-{other}")
                else:
                    members.append({"unit": unit, "bus": None, "index": None, "via": "stack"})
                continue
            for index, bus in entries:
                if (bus.instance or "A") != instance:
                    continue
                if in_stack and bus.connector not in (None, "stack"):
                    continue  # a bus on a side connector of a stack board joins the backbone only if a harness says so
                members.append({"unit": unit, "bus": bus, "index": index, "via": "stack" if in_stack else "harness"})
                break
        return members

    def option_for(self, unit: Unit, test) -> tuple[str, str] | None:
        """Find one option choice of the unit's part that makes ``test(part)`` true."""
        base = self.cat.part(unit.part_id)
        for name, option in base.options.items():
            for choice in option.choices:
                if unit.sel.options.get(name, option.default) == choice:
                    continue
                try:
                    candidate = apply_options(base, {**unit.sel.options, name: choice})
                except GencubeError:
                    continue
                if test(candidate):
                    return name, choice
        return None

    def allocate_buses(self) -> None:
        profile = self.profile
        core = {p.function for p in profile.pins.values()}
        link = {s.function for s in profile.link_signals}
        out: dict[str, Any] = {"i2c": {}, "can": {}}
        proposals: list[dict] = []
        available = {("i2c", "A"): F.I2C_A_SDA in core, ("i2c", "B"): F.I2C_B_SDA in core, ("can", "A"): F.CAN_A_L in core, ("can", "B"): F.CAN_B_L in core or "CAN_B" in link}
        for bus_type in (BusType.i2c, BusType.can):
            for instance in ("A", "B"):
                members = self.bus_members(bus_type, instance)
                if not members:
                    continue
                name = f"{bus_type.value.upper()}-{instance}"
                if not available[(bus_type.value, instance)]:
                    # the adapters leave such a bus open on every board, so there is nothing to allocate
                    self.note("bus_not_in_profile", WARNING, "buses", bus=name, units=", ".join(m["unit"].designator for m in members), profile=profile.id)
                    continue
                rows, known = [], {}
                for m in members:
                    unit, bus = m["unit"], m["bus"]
                    ident = None if bus is None else _val(bus.address if bus_type == BusType.i2c else bus.node_id)
                    fitted = Fitted.unknown if bus is None else (bus.pullups if bus_type == BusType.i2c else bus.termination)
                    m["ident"], m["fitted"] = ident, fitted
                    rows.append({"designator": unit.designator, "part": unit.part_id, "via": m["via"], "recorded": ident,
                                 "shown": _hexaddr(ident) if bus_type == BusType.i2c and ident is not None else ident,
                                 ("pullups" if bus_type == BusType.i2c else "termination"): str(fitted)})
                    if ident is not None:
                        known.setdefault(ident, []).append(m)
                used = set(known)
                # clashes: look for an option that moves one unit to a free address
                for ident, group in known.items():
                    if len(group) < 2:
                        continue
                    shown = _hexaddr(ident) if bus_type == BusType.i2c else str(ident)
                    unresolved = len(group) - 1
                    for m in group[1:]:
                        unit, index = m["unit"], m["index"]
                        attr = "address" if bus_type == BusType.i2c else "node_id"

                        def free(candidate, index=index, attr=attr):
                            if index is None or index >= len(candidate.buses):
                                return False
                            value = _val(getattr(candidate.buses[index], attr))
                            return value is not None and value not in used and value not in I2C_RESERVED

                        found = self.option_for(unit, free)
                        if found:
                            new = _val(getattr(apply_options(self.cat.part(unit.part_id), {**unit.sel.options, found[0]: found[1]}).buses[index], attr))
                            used.add(new)
                            unresolved -= 1
                            proposals.append({"designator": unit.designator, "option": found[0], "choice": found[1], "bus": name, "reason": both("proposal.reason_clash", bus=name, ident=shown), "result": _hexaddr(new) if bus_type == BusType.i2c else new})
                        elif bus_type == BusType.can:
                            new = next(i for i in range(1, 256) if i not in used)
                            used.add(new)
                            unresolved -= 1
                            next(r for r in rows if r["designator"] == unit.designator)["proposed"] = new
                            self.note("can_id_reassign", WARNING, "buses", unit.designator, bus=name, designator=unit.designator, ident=shown, new=new)
                    code = ("i2c_clash" if bus_type == BusType.i2c else "can_id_clash") + ("" if unresolved else "_resolved")
                    self.note(code, ERROR if unresolved else WARNING, "buses", bus=name, ident=shown, units=", ".join(m["unit"].designator for m in group))
                for m in members:
                    if m["ident"] is not None and m["unit"].quantity > 1:
                        self.note("bus_quantity", WARNING, "buses", m["unit"].designator, bus=name, designator=m["unit"].designator, quantity=m["unit"].quantity, ident=_hexaddr(m["ident"]) if bus_type == BusType.i2c else str(m["ident"]))
                    if m["ident"] is not None:
                        if bus_type == BusType.i2c and isinstance(m["ident"], int) and m["ident"] in I2C_RESERVED:
                            self.note("i2c_reserved", WARNING, "buses", m["unit"].designator, bus=name, designator=m["unit"].designator, ident=_hexaddr(m["ident"]))
                        continue
                    row = next(r for r in rows if r["designator"] == m["unit"].designator)
                    if bus_type == BusType.can:
                        ids = []
                        for _ in range(m["unit"].quantity):  # each fitted unit is its own node
                            ids.append(next(i for i in range(1, 256) if i not in used))
                            used.add(ids[-1])
                        row["proposed"] = ids[0] if len(ids) == 1 else ids
                        self.note("can_id_proposed", INFO, "buses", m["unit"].designator, bus=name, designator=m["unit"].designator, new=", ".join(str(i) for i in ids))
                    else:
                        self.need(m["unit"], "i2c_address")
                        self.note("i2c_address_unknown", WARNING, "buses", m["unit"].designator, bus=name, designator=m["unit"].designator)
                # pull-ups and terminators
                need = profile.bus_rules.i2c_pullup_sets_per_bus if bus_type == BusType.i2c else profile.bus_rules.can_terminators_per_bus
                what = "pullups" if bus_type == BusType.i2c else "terminators"
                attr = "pullups" if bus_type == BusType.i2c else "termination"
                fitted = [m for m in members if m["fitted"] == Fitted.fitted]
                unsure = [m for m in members if m["fitted"] in (Fitted.unknown, Fitted.optional)]
                keep = self.keepers(bus_type, members, need)
                settings = []
                for m in members:
                    unit, index = m["unit"], m["index"]
                    want = Fitted.fitted if unit.designator in keep else Fitted.not_fitted
                    if m["fitted"] == want:
                        continue

                    def matches(candidate, index=index, want=want, attr=attr):
                        return index is not None and index < len(candidate.buses) and getattr(candidate.buses[index], attr) == want

                    found = self.option_for(unit, matches) if index is not None else None
                    if found:
                        proposals.append({"designator": unit.designator, "option": found[0], "choice": found[1], "bus": name, "reason": both(f"proposal.reason_{what}", bus=name, need=need), "result": str(want)})
                        settings.append({"designator": unit.designator, "set": str(want), "by": "option", "option": found[0], "choice": found[1]})
                    else:
                        settings.append({"designator": unit.designator, "set": str(want), "by": "link_or_rework", "recorded": str(m["fitted"])})
                count_params = dict(bus=name, count=len(fitted), need=need, units=", ".join(m["unit"].designator for m in fitted) or "-", unsure=", ".join(m["unit"].designator for m in unsure) or "-", keep=", ".join(keep) or "-")
                if len(fitted) == need and not unsure:
                    self.note(f"{what}_ok", INFO, "buses", **count_params)
                elif len(fitted) > need:
                    self.note(f"{what}_too_many", ERROR, "buses", **count_params)
                elif unsure:
                    self.note(f"{what}_unsure", WARNING, "buses", **count_params)
                else:
                    self.note(f"{what}_too_few", ERROR, "buses", **count_params)
                out[bus_type.value][instance] = {"members": rows, what: {"needed": need, "fitted": [m["unit"].designator for m in fitted], "not_known_or_selectable": [m["unit"].designator for m in unsure], "proposed_at": keep, "settings": settings}}
        out["option_proposals"] = proposals
        self.report["buses"] = out

    def keepers(self, bus_type: BusType, members: list[dict], need: int) -> list[str]:
        """Where the pull-up set or the terminators should sit."""
        if bus_type == BusType.i2c:
            fitted = [m for m in members if m["fitted"] == Fitted.fitted]
            for pool in (fitted, members):  # a set already fitted stays where it is; the computer is preferred, then the power system
                for category in (Category.obc, Category.eps):
                    for m in pool:
                        if m["unit"].part.category == category:
                            return [m["unit"].designator]
                if pool:
                    return [pool[0]["unit"].designator]
            pool = fitted or members
            return [pool[0]["unit"].designator] if pool else []
        # CAN: the two physical ends of the bus. Stack boards in stack order, then harness units.
        order = [u.designator for name in sorted(self.stacks) for u in self.stacks[name]]
        on_bus = sorted(members, key=lambda m: (m["via"] != "stack", order.index(m["unit"].designator) if m["unit"].designator in order else 10**6))
        names = [m["unit"].designator for m in on_bus]
        if len(names) <= need:
            return names
        return [names[0], names[-1]]

    # -- 5. harnesses ----------------------------------------------------------
    def plan_harness(self) -> None:
        classes = self.cat.port_classes().classes
        computer, power = self.first(Category.obc), self.first(Category.eps, Category.battery)
        radios = [u for u in self.units if u.part is not None and u.part.category in RADIO_CATEGORIES]
        entries = []
        for unit in self.units:
            part = unit.part
            if part is None or unit.sel.stack is not None or part.category in NO_HARNESS:
                continue
            ports = {name: (port.port_class, port.connector, "recorded") for name, port in part.ports.items() if port.connector != "stack"}
            if not ports:
                derived = [BUS_PORT_CLASS[b.type] for b in part.buses if b.type in BUS_PORT_CLASS]
                if part.category == Category.gnss and any(b.type == BusType.uart for b in part.buses):
                    derived = [PortClass.P4]
                if derived:
                    ports = {f"port{i}": (cls, None, "from_bus") for i, cls in enumerate(dict.fromkeys(derived), 1)}
                elif part.category in CATEGORY_PORT_CLASS:
                    ports = {"port1": (CATEGORY_PORT_CLASS[part.category], None, "category_default")}
                elif part.category in (Category.antenna,):
                    ports = {"rf": (None, None, "coax")}
                elif part.category == Category.solar_panel:
                    ports = {"array": (None, None, "solar_input")}
                else:
                    ports = {"port1": (None, None, "unknown")}
            for port_name, (cls, connector, basis) in ports.items():
                if basis in ("category_default", "unknown", "from_bus"):
                    self.need(unit, "port_class")
                has_pins = bool(connector and connector in part.connectors and part.connectors[connector].pins) or (connector is None and any(c.pins for c in part.connectors.values()))
                if not has_pins and basis not in ("coax",):
                    self.need(unit, "connector_pin_tables")
                if basis == "coax":
                    # the coaxial cable of an antenna ends at a radio, not at the computer; with several radios the team assigns it
                    source = radios[0] if len(radios) == 1 else None
                else:
                    source = (power if cls in POWER_SIDE_CLASSES or basis == "solar_input" else computer)
                key = "|".join([unit.part_id, part.identity.variant or "-", part.identity.revision or "-", port_name])
                entries.append({
                    "id": f"W-{unit.designator}-{port_name}", "harness_key": key, "unit": unit.designator, "part": unit.part_id,
                    "variant": part.identity.variant, "revision": part.identity.revision, "port": port_name,
                    "port_class": str(cls) if cls else None, "port_class_basis": basis,
                    "port_class_name": dict(classes[cls].name) if cls else None,
                    "signals": [str(s) for s in classes[cls].signals] if cls else [],
                    "unit_connector": connector, "platform_end": source.designator if source else None,
                    "platform_end_basis": "proposed" if source else "to_assign",
                    "slot": unit.sel.slot, "quantity": unit.quantity,
                    "pin_data": "recorded" if has_pins else "define_or_upload",
                })
                if source is None and cls is not None:
                    self.note("harness_no_platform_end", WARNING, "harness", unit.designator, designator=unit.designator, port_class=str(cls))
        designators = {u.designator for u in self.units} | {"payload"}
        offered = set(self.contract.data_interfaces) if self.contract is not None else set()
        for h in self.mission.harness:
            ends = [h.from_.split(".")[0], h.to.split(".")[0]]
            unknown = [e for e in ends if e not in designators]
            if unknown:
                self.note("harness_unknown_end", ERROR, "harness", harness=h.id, ends=", ".join(unknown))
            if "payload" in ends and h.port_class and self.contract is not None and h.port_class not in offered:
                self.note("harness_class_not_offered", ERROR, "harness", harness=h.id, port_class=str(h.port_class), contract=self.contract.id)
            entries.append({
                "id": h.id, "harness_key": f"mission|{h.id}", "unit": h.to, "from": h.from_, "port_class": str(h.port_class) if h.port_class else None,
                "port_class_basis": "mission", "port_class_name": dict(classes[h.port_class].name) if h.port_class else None,
                "signals": [str(s) for s in classes[h.port_class].signals] if h.port_class else [], "platform_end": h.from_, "platform_end_basis": "mission",
                "pin_data": "define_or_upload" if "payload" in ends else "see_units", **({"note": h.note} if h.note else {}),
            })
        # inhibits always go by harness (owner ruling)
        if power is not None:
            wired = bool(power.part.inhibits)
            entries.append({
                "id": "W-inhibits", "harness_key": "|".join([power.part_id, power.part.identity.variant or "-", power.part.identity.revision or "-", "inhibits"]),
                "unit": power.designator, "part": power.part_id, "port": "inhibits", "port_class": None, "port_class_basis": "owner_ruling",
                "signals": ["INH_RBF", "INH_SEP", "INH_KILL"], "platform_end": "switches", "platform_end_basis": "owner_ruling",
                "pin_data": "recorded" if wired else "define_or_upload", "text": both("harness.inhibits"),
            })
            if not wired:
                self.need(power, "inhibit_wiring")
        else:
            self.note("no_power_system", ERROR, "harness")
        self.report["harness"] = entries
        # GC-B: link harness between stacks
        if self.profile.architecture == "linked_stacks":
            names = sorted(self.stacks)
            home = power.sel.stack if power is not None and power.sel.stack in names else (names[0] if names else None)
            signals = [{"function": s.function, "pins_decided": s.pins_decided, "description": s.description} for s in self.profile.link_signals]
            links = []
            for a, b in zip(names, names[1:]):
                links.append({"id": f"L-{a}-{b}", "kind": "data_chain", "from": a, "to": b, "carries": ["I2C_A", "I2C_B", "CAN_A", "CAN_B", "SHUTDOWN"]})
            for name in names:
                if name != home and home is not None:
                    links.append({"id": f"P-{home}-{name}", "kind": "power_star", "from": home, "to": name, "carries": ["VBAT", "P5V", "P3V3", "GND"]})
            if names:
                links.append({"id": "L-debug", "kind": "debug_port", "from": (computer.sel.stack if computer is not None and computer.sel.stack else names[0]), "to": "access port", "carries": ["DEBUG_PORT"]})
            undecided = [s["function"] for s in signals if not s["pins_decided"]]
            if undecided:
                self.note("link_pins_undecided", WARNING, "harness", signals=", ".join(undecided), profile=self.profile.id)
            self.report["link_harness"] = {"topology": both("harness.link_topology"), "power_home_stack": home, "signals": signals, "links": links,
                                           "can_terminator_ends": [names[0], names[-1]] if len(names) > 1 else names}

    # -- 6. budgets --------------------------------------------------------------
    def budgets(self) -> None:
        mission, ff = self.mission, self.form_factor
        rows, known_g, unknown = [], 0.0, []
        moments = [0.0, 0.0, 0.0]
        centred: list[str] = []
        for unit in self.units:
            if unit.part is None:
                continue
            mass = _val(unit.part.mechanical.mass)
            row = {"designator": unit.designator, "part": unit.part_id, "quantity": unit.quantity, "mass_g": mass, "confidence": self.confidence(unit, unit.part.mechanical.mass) if mass is not None else "unknown"}
            if mass is None:
                unknown.append(unit.designator)
                self.need(unit, "mass")
            else:
                total = float(mass) * unit.quantity
                known_g += total
                position = self.positions.get(unit.designator)
                if position is None:
                    centred.append(unit.designator)
                    position = (0.0, 0.0, 0.0)
                row["position_mm"] = [round(c, 1) for c in position]
                for i in range(3):
                    moments[i] += total * position[i]
            rows.append(row)
        adapters_n = sum(1 for b in self.builds.values() if b.blank != AdapterBlank.none)
        adapters_g = adapters_n * self.p.adapter_mass_g
        for designator, build in self.builds.items():
            if build.blank != AdapterBlank.none and self.positions.get(designator):
                for i in range(3):
                    moments[i] += self.p.adapter_mass_g * self.positions[designator][i]
        payload_g, payload_unknown = None, False
        if mission.payload is not None and mission.payload.part is None:
            payload_g = _val(mission.payload.mass)
            payload_unknown = payload_g is None
            if payload_g is None:
                self.note("payload_mass_unknown", WARNING, "budgets")
            else:
                position = self.payload_position
                if position is None:
                    centred.append("payload")
                    position = (0.0, 0.0, 0.0)
                for i in range(3):
                    moments[i] += float(payload_g) * position[i]
        listed = known_g + adapters_g + (float(payload_g) if payload_g else 0.0)
        harness_g = listed * self.p.harness_fraction
        total_g = listed + harness_g
        self.assume("adapter_mass", self.p.adapter_mass_g, "g")
        self.assume("harness_fraction", round(self.p.harness_fraction * 100, 1), "%")
        self.assume("cog_positions", None)
        cog = [round(m / total_g, 1) for m in moments] if total_g > 0 else None
        mass = {
            "parts": rows, "parts_known_g": round(known_g, 1), "unknown_mass": unknown, "adapters": {"count": adapters_n, "each_g": self.p.adapter_mass_g, "total_g": adapters_g},
            "payload_g": payload_g, "payload_mass_unknown": payload_unknown, "harness_allowance_g": round(harness_g, 1), "total_g": round(total_g, 1), "total_kg": round(total_g / 1000, 3),
            "is_lower_bound": bool(unknown) or payload_unknown, "limits": [],
        }
        if unknown:
            self.note("mass_lower_bound", WARNING, "budgets", count=len(unknown), units=", ".join(unknown))
        limits = [("cds", "CubeSat Design Specification Rev 14.1", ff.cds.mass_max_kg, ff.cds.cog_limit_mm, None)]
        chosen = self.p.dispenser or mission.launch.deployer
        if chosen and chosen not in ff.dispensers:
            self.note("dispenser_unknown", WARNING, "budgets", dispenser=chosen, known=", ".join(ff.dispensers))
            chosen = None
        for key, disp in ff.dispensers.items():
            if chosen in (None, key):
                limits.append((key, disp.name, disp.mass_max_kg, disp.cog_limit_mm, disp))
        cog_rows = []
        for key, name, mass_limit, cog_limit, disp in limits:
            limit = number(mass_limit)
            fits = None if limit is None else total_g / 1000 <= limit
            if fits and mass["is_lower_bound"]:
                fits = None   # a lower bound under the limit settles nothing: the answer is unknown until every mass is known
            mass["limits"].append({"against": key, "name": name if isinstance(name, dict) else {"en": name, "fr": name}, "limit_kg": limit, "confidence": _conf(mass_limit), "margin_kg": None if limit is None else round(limit - total_g / 1000, 3), "fits": fits,
                                   **({"launch": disp.launch, "retention": disp.retention} if disp is not None else {})})
            relevant = disp is None or disp.launch == "free_flyer" or chosen == key
            if fits is False:
                self.note("mass_over", ERROR if relevant else WARNING, "budgets", against=key, total=total_g / 1000, limit=float(limit))
            box = number(cog_limit)
            if cog is not None:
                ok = None if not isinstance(box, list) else all(abs(c) <= b for c, b in zip(cog, box))
                cog_rows.append({"against": key, "limit_mm": box, "confidence": _conf(cog_limit), "fits": ok})
                if ok is False:
                    # a first estimate from slot positions, with the structure and panels left out: a warning, never an error
                    self.note("cog_over", WARNING, "budgets", against=key, cog=", ".join(str(c) for c in cog), limit=", ".join(str(b) for b in box))
            if disp is not None and disp.retention == "tab" and chosen == key:
                self.note("tab_dispenser", ERROR, "budgets", dispenser=key)
        if mass["limits"] and mass["limits"][0]["fits"]:
            self.note("mass_ok", INFO, "budgets", total=total_g / 1000, limit=float(mass["limits"][0]["limit_kg"]))
        elif mass["limits"] and mass["limits"][0]["fits"] is None and mass["is_lower_bound"]:
            self.note("mass_fit_unknown", WARNING, "budgets", total=total_g / 1000, limit=float(mass["limits"][0]["limit_kg"]))
        self.report["budgets"] = {"mass": mass, "centre_of_gravity": {"estimate_mm": cog, "from_geometric_centre": True, "placed_at_centre": centred, "assumption": both("assumption.cog_positions", value=None), "limits": cog_rows}}
        if centred:
            self.note("cog_centred_units", INFO, "budgets", units=", ".join(centred))
        self.power_budget()
        self.payload_contract()

    def load_for(self, unit: Unit, mode_id: str, mode) -> tuple[float | None, str]:
        given = mode.power_w.get(unit.designator)
        if given is not None and given.value is not None:
            return float(given.value) * unit.quantity, "mission"   # a mode power is for one unit, as in gencube.generate
        loads = unit.part.power.loads
        for key, basis in ((mode_id, "part_record"), ("nominal", "part_record_nominal"), ("idle", "part_record_idle")):
            if key in loads and loads[key].value is not None:
                return float(loads[key].value) * unit.quantity, basis
        return None, "unknown"

    def power_budget(self) -> None:
        mission = self.mission
        modes_out = {}
        passive = {Category.mechanical_adapter, Category.structure, Category.antenna, Category.solar_panel, Category.reference_backbone}
        self.mode_loads: dict[str, dict[str, float]] = {}
        fallback_used = set()
        payload_unknown: list[str] = []
        for mode_id, mode in mission.operations.modes.items():
            rows, total, unknown = [], 0.0, []
            self.mode_loads[mode_id] = {}
            for unit in self.units:
                if unit.part is None or unit.part.category in passive:
                    continue
                watts, basis = self.load_for(unit, mode_id, mode)
                rows.append({"designator": unit.designator, "power_w": watts, "basis": basis})
                if watts is None:
                    unknown.append(unit.designator)
                    self.need(unit, "power_by_mode")
                else:
                    total += watts
                    self.mode_loads[mode_id][unit.designator] = watts
                    if basis in ("part_record_nominal", "part_record_idle"):
                        fallback_used.add(unit.designator)
            payload = mode.power_w.get("payload")
            payload_w = float(payload.value) if payload is not None and payload.value is not None else None
            if mission.payload is not None:
                # a payload power the mission does not state for this mode is unknown, never taken as zero
                rows.append({"designator": "payload", "power_w": payload_w, "basis": "mission" if payload_w is not None else "unknown"})
                if payload_w is None:
                    unknown.append("payload")
                    payload_unknown.append(mode_id)
                else:
                    total += payload_w
            duty = _val(mode.duty)
            entry = {"name": mode.name, "duty": duty, "loads": rows, "total_w": round(total, 3), "unknown": unknown, "is_lower_bound": bool(unknown), "payload_w": payload_w}
            vbat = self.profile.electrical.rails.get(F.VBAT)
            pin_a = _val(self.profile.electrical.pin_current_max)
            pins = [p for p, core in self.profile.pins.items() if core.function == F.VBAT]
            if vbat is not None and vbat.min and pin_a and pins:
                amps = total / vbat.min
                limit = pin_a * len(pins)
                entry["battery_bus"] = {"current_a_at_min_voltage": round(amps, 3), "pins": len(pins), "pin_current_a": pin_a, "limit_a": limit, "fits": amps <= limit, "confidence": _conf(self.profile.electrical.pin_current_max)}
                if amps > limit:
                    self.note("bus_current_over", ERROR, "budgets", mode=mode_id, amps=float(amps), limit=float(limit), pins=len(pins), pin=float(pin_a))
            modes_out[mode_id] = entry
        duties = [m["duty"] for m in modes_out.values()]
        average = None
        if modes_out and all(isinstance(d, (int, float)) for d in duties) and abs(sum(duties) - 1.0) < 0.01:
            average = round(sum(m["total_w"] * m["duty"] for m in modes_out.values()), 3)
        if not modes_out:
            self.note("no_modes", WARNING, "budgets")
        elif average is None:
            self.note("no_duties", INFO, "budgets")
        if fallback_used:
            self.note("power_fallback", INFO, "budgets", units=", ".join(sorted(fallback_used)))
        if payload_unknown:
            self.note("payload_power_unknown", WARNING, "budgets", modes=", ".join(payload_unknown))
        unknown_all = sorted({u for m in modes_out.values() for u in m["unknown"]})
        if unknown_all:
            self.note("power_lower_bound", WARNING, "budgets", units=", ".join(unknown_all))
        self.report["budgets"]["power"] = {"modes": modes_out, "orbit_average_w": average, "note": both("budget.power_scope"), "pin_current_assumption": {"value": _val(self.profile.electrical.pin_current_max), "unit": "A", "confidence": _conf(self.profile.electrical.pin_current_max), "note": self.profile.electrical.pin_current_max.note}}

    def payload_contract(self) -> None:
        payload, contract = self.mission.payload, self.contract
        if payload is None:
            self.report["payload_contract"] = None
            return
        if contract is None:
            self.report["payload_contract"] = {"contract": payload.contract, "found": False}
            return
        checks = []

        def add(item: str, value, limit, ok, unit: str | None = None):
            checks.append({"item": item, "payload": value, "contract": limit, "unit": unit, "fits": ok})
            if ok is False:
                self.note("contract_over", ERROR, "payload", item_en=t(f"contract.{item}", "en"), item_fr=t(f"contract.{item}", "fr"), value=str(value), limit=str(limit), contract=contract.id)

        mass, limit = _val(payload.mass), _val(contract.mass_max)
        add("mass", mass, limit, None if mass is None or limit is None else mass <= limit, "g")
        volume, envelope = _val(payload.volume_mm), _val(contract.volume_mm)
        add("volume", volume, envelope, None if not (isinstance(volume, list) and isinstance(envelope, list)) else all(a <= b for a, b in zip(volume, envelope)), "mm")
        for rail, value in payload.power.items():
            offered = contract.power.get(rail)
            add(f"power_{rail}" if rail in ("P5V", "P3V3", "VBAT") else "power_other", _val(value), _val(offered), None if _val(value) is None or _val(offered) is None else _val(value) <= _val(offered), "W")
        missing = [str(c) for c in payload.data_interfaces if c not in contract.data_interfaces]
        add("data_interfaces", [str(c) for c in payload.data_interfaces], [str(c) for c in contract.data_interfaces], not missing)
        if payload.thermal_class is not None and contract.thermal_class is not None:
            a, b = THERMAL_RANK.get(payload.thermal_class), THERMAL_RANK.get(contract.thermal_class)
            add("thermal_class", str(payload.thermal_class), str(contract.thermal_class), None if a is None or b is None else a <= b)
        peak_offer = sum(float(v.value) for v in contract.power_peak.values() if v.value is not None) or None
        average_offer = sum(float(v.value) for v in contract.power.values() if v.value is not None) or None
        modes = self.report["budgets"]["power"]["modes"]
        if modes:
            stated = [m["payload_w"] for m in modes.values() if m["payload_w"] is not None]
            worst = max(stated) if stated else None
            ceiling = peak_offer or average_offer
            ok = None if ceiling is None or worst is None else worst <= ceiling
            if ok and len(stated) < len(modes):
                ok = None   # some modes state no payload power: the largest stated value is not known to be the peak
            add("mode_power_peak" if peak_offer else "mode_power", worst, ceiling, ok, "W")
        self.report["payload_contract"] = {"contract": contract.id, "found": True, "contract_confidence": str(contract.provenance.confidence or "unknown"), "checks": checks}
        if str(contract.provenance.confidence) == "assumed":
            self.note("contract_placeholder", INFO, "payload", contract=contract.id)

    # -- 7. thermal and grounding ---------------------------------------------------
    def thermal(self) -> None:
        table = read_yaml(Path(__file__).parent / "data" / "thermal_classes.yaml")
        classes = table["classes"]
        modes = self.report["budgets"]["power"]["modes"]
        average_known = self.report["budgets"]["power"]["orbit_average_w"] is not None
        groups: dict[str, list[Unit]] = {name: list(members) for name, members in self.stacks.items()}
        outside = [u for u in self.units if u.part is not None and u.sel.stack is None and u.part.category not in (Category.mechanical_adapter,)]
        if outside:
            groups["(outside the stacks)"] = outside
        out = {}
        warn_conductance = False
        for name, members in groups.items():
            rows, sums = [], {}
            for unit in members:
                cls = unit.part.thermal.thermal_class
                watts, basis = self.dissipation(unit, modes, average_known)
                row = {"designator": unit.designator, "thermal_class": str(cls) if cls else "unknown", "dissipation_w": None if watts is None else round(watts, 3), "basis": basis}
                if cls in (None, ThermalClass.unknown):
                    if unit.part.category not in (Category.structure, Category.antenna):
                        self.need(unit, "thermal_class")
                        row["thermal_class"] = "unknown"
                    rows.append(row)
                    continue
                info = classes[str(cls)]
                capacity = info["capacity_w"]["value"]
                if cls == ThermalClass.T2 and capacity is not None:
                    capacity = capacity * self.p.t2_faces_u
                row["capacity_w"] = capacity
                bucket = sums.setdefault(str(cls), {"units": 0, "dissipation_w": 0.0, "capacity_w": 0.0 if capacity is not None else None, "unknown_dissipation": []})
                bucket["units"] += 1
                if capacity is not None and bucket["capacity_w"] is not None:
                    bucket["capacity_w"] += capacity
                warn_conductance = warn_conductance or info.get("measured_conductance_warning", False)
                if cls == ThermalClass.T4:
                    self.note("thermal_t4", WARNING, "thermal", unit.designator, designator=unit.designator)
                if watts is None:
                    bucket["unknown_dissipation"].append(unit.designator)
                    self.need(unit, "dissipation")
                else:
                    bucket["dissipation_w"] += watts
                    row["fits"] = None if capacity is None else watts <= capacity
                    if capacity is not None and watts > capacity:
                        self.note("thermal_over", ERROR, "thermal", unit.designator, designator=unit.designator, cls=str(cls), watts=float(watts), capacity=float(capacity))
                rows.append(row)
            for cls, bucket in sums.items():
                bucket["dissipation_w"] = round(bucket["dissipation_w"], 3)
                bucket["fits"] = None if bucket["capacity_w"] is None else bucket["dissipation_w"] <= bucket["capacity_w"]
                if bucket["fits"] is False:
                    self.note("thermal_sum_over", ERROR, "thermal", stack=name, cls=cls, watts=float(bucket["dissipation_w"]), capacity=float(bucket["capacity_w"]))
            out[name] = {"units": rows, "sums": sums}
        unknown = sorted({r["designator"] for g in out.values() for r in g["units"] if r["thermal_class"] == "unknown"})
        if unknown:
            self.note("thermal_class_unknown", WARNING, "thermal", units=", ".join(unknown))
        if warn_conductance:
            self.note("thermal_conductance", WARNING, "thermal")
        self.report["thermal"] = {
            "capacities": {k: {"capacity_w": v["capacity_w"]["value"], "confidence": v["capacity_w"]["confidence"], "rule": v["rule"]} for k, v in classes.items()},
            "source": table["provenance"]["source"], "warning": both("note.thermal_conductance"),
            "dissipation_basis": "orbit_average" if average_known else "worst_mode", "groups": out,
        }
        # grounding mix over the whole spacecraft
        by_class: dict[str, list[str]] = {}
        for unit in self.units:
            if unit.part is None or unit.part.category in (Category.mechanical_adapter, Category.structure, Category.reference_backbone):
                continue
            cls = unit.part.grounding.grounding_class
            by_class.setdefault(str(cls), []).append(unit.designator)
            if cls == GroundingClass.unknown:
                self.need(unit, "grounding_class")
        hard = by_class.get("hard_tied", [])
        if len(hard) > 1:
            self.note("ground_multiple_hard", ERROR, "grounding", units=", ".join(hard))
        for designator in hard:
            if self.unit(designator).part.category not in (Category.eps, Category.battery):
                self.note("ground_hard_not_eps", WARNING, "grounding", designator, designator=designator)
        if by_class.get("unknown"):
            self.note("ground_unknown", WARNING, "grounding", units=", ".join(by_class["unknown"]))
        if by_class.get("rf"):
            self.note("ground_rf", INFO, "grounding", units=", ".join(by_class["rf"]))
        if not by_class.get("unknown") and len(hard) <= 1:
            self.note("ground_ok", INFO, "grounding")
        self.report["grounding"] = {"by_class": by_class, "reference": both("grounding.reference")}

    def dissipation(self, unit: Unit, modes: dict, average_known: bool) -> tuple[float | None, str]:
        recorded = unit.part.thermal.dissipation
        per_mode = {}
        for mode_id, mode in modes.items():
            if mode_id in recorded and recorded[mode_id].value is not None:
                per_mode[mode_id] = float(recorded[mode_id].value)
            elif unit.designator in self.mode_loads.get(mode_id, {}):
                per_mode[mode_id] = self.mode_loads[mode_id][unit.designator]
        if not modes:
            values = [float(v.value) for v in recorded.values() if v.value is not None] or [float(v.value) for v in unit.part.power.loads.values() if v.value is not None]
            return (max(values), "worst_recorded") if values else (None, "unknown")
        if len(per_mode) < len(modes):
            return None, "unknown"
        if average_known:
            return sum(per_mode[m] * modes[m]["duty"] for m in modes), "orbit_average"
        return max(per_mode.values()), "worst_mode"

    # -- 8. export -------------------------------------------------------------------
    def export(self) -> None:
        rows, flagged = [], []
        for unit in self.units:
            if unit.part is None:
                continue
            part = unit.part
            status = part.export_control.status
            watch = EXPORT_WATCH.get(part.category)
            if status in (ExportStatus.permit_required, ExportStatus.controlled):
                flag = "controlled"
            elif watch:
                flag = "check"
            else:
                flag = "none"
            if flag != "none":
                flagged.append(unit.designator)
                rows.append({"designator": unit.designator, "part": unit.part_id, "category": str(part.category), "status": str(status), "flag": flag,
                             "basis": part.export_control.basis, "text": both(f"export.{flag}_{watch}" if watch and flag == "check" else f"export.{flag}")})
                self.note("export_flag", WARNING, "export", unit.designator, designator=unit.designator, part=unit.part_id, text_en=rows[-1]["text"]["en"], text_fr=rows[-1]["text"]["fr"])
        if not flagged:
            self.note("export_none", INFO, "export")
        self.report["export"] = {"flagged": rows, "reference_design_ok": not flagged, "rule": both("export.rule"), "legal_notice": both("legal.notice")}

    # -- 9. completeness -----------------------------------------------------------------
    def completeness(self) -> None:
        ids = [u.part_id for u in self.units if u.part is not None]
        core = design_completeness(self.cat, ids)
        per_part: dict[str, dict] = {}
        for unit in self.units:
            per_part.setdefault(unit.part_id, {"part": unit.part_id, "designators": [], "uploads": [], "define": []})["designators"].append(unit.designator)
        for need in core.uploads:
            entry = per_part[need.part]
            entry["uploads"].append({
                "group": str(need.group), "status": str(need.status), "item": need.item, "vendor_document": need.vendor_document, "how_to_obtain": need.how_to_obtain,
                "text": {lang: t("completeness.define_or_upload", lang, what=format_upload(need, lang)) for lang in ("en", "fr")},
            })
        covered = {(n.part, n.item) for n in core.uploads}
        for need in self.needs:
            if (need["part"], need["item"]) in covered:
                continue
            entry = per_part[need["part"]]
            if need["item"] not in [d["item"] for d in entry["define"]]:
                entry["define"].append({"item": need["item"], "text": {lang: t("completeness.define_or_upload", lang, what=t(f"define.{need['item']}", lang)) for lang in ("en", "fr")}})
        missing_parts = [u.designator for u in self.units if u.part is None]
        parts = [p for p in per_part.values() if p["uploads"] or p["define"]]
        complete = not parts and not missing_parts
        count = sum(len(p["uploads"]) + len(p["define"]) for p in parts)
        self.report["completeness"] = {
            "status": "complete" if complete else "incomplete",
            "text": both("completeness.complete") if complete else both("completeness.incomplete", count=count, parts=len(parts)),
            "items": count, "parts": parts, "unresolved_parts": missing_parts,
        }
        self.note("design_complete" if complete else "design_incomplete", INFO if complete else WARNING, "completeness", count=count, parts=len(parts))

    # -- run --------------------------------------------------------------------------------
    def run(self) -> Design:
        mission, cat = self.mission, self.cat
        self.profile = cat.profile(mission.profile)
        self.form_factor: FormFactor = load_form_factor(cat.root, str(mission.size))
        self.contract = None
        if mission.payload is not None:
            try:
                self.contract = cat.contract(mission.payload.contract)
            except GencubeError:
                self.note("contract_unknown", ERROR, "payload", contract=mission.payload.contract)
        self.report = {
            "schema": DESIGN_SCHEMA,
            "mission": {"id": mission.id, "name": mission.identity.name, "version": mission.identity.version, "date": mission.identity.date, "size": str(mission.size), "custom_size": mission.custom_size, "profile": mission.profile, "language": mission.language},
            # the mission as read, so that the report can stand in for the mission file in gencube.analysis and gencube.generate
            "mission_input": dump_model(mission),
            "generated_by": "gencube.configurator",
            "status": None,
            "summary": {},
            "data_tiers": {},
            "parameters": {},
        }
        if mission.size not in self.profile.sizes and not mission.custom_size:
            self.note("size_not_in_profile", ERROR, "general", size=str(mission.size), profile=self.profile.id, sizes=", ".join(str(s) for s in self.profile.sizes))
        if self.form_factor.custom:
            self.note("custom_size", WARNING, "general", size=str(mission.size), text_en=local(self.form_factor.note, "en"), text_fr=local(self.form_factor.note, "fr"))
        # GC-B battery class while the profile leaves it undecided
        vbat = self.profile.electrical.rails.get(F.VBAT)
        if vbat is None or not vbat.known:
            chosen = self.p.battery_class
            if chosen in BATTERY_CLASSES:
                lo, hi = BATTERY_CLASSES[chosen]
                rails = dict(self.profile.electrical.rails)
                rails[F.VBAT] = Range(min=lo, max=hi, unit="V", confidence=Confidence.assumed, note=f"battery class {chosen} taken as a run parameter")
                self.profile = self.profile.model_copy(update={"electrical": self.profile.electrical.model_copy(update={"rails": rails})})
                self.report["parameters"]["battery_class"] = {"value": chosen, "basis": "parameter", "vbat_v": [lo, hi]}
                self.note("battery_class_assumed", WARNING, "general", cls=chosen, lo=lo, hi=hi)
            else:
                self.report["parameters"]["battery_class"] = {"value": None, "basis": "undecided"}
                self.note("battery_class_undecided", WARNING, "general", profile=self.profile.id)
        self.resolve()
        self.plan_stacks()
        self.check_and_adapt()
        self.finish_slots()
        self.allocate_buses()
        self.plan_harness()
        self.budgets()
        self.thermal()
        self.export()
        self.completeness()
        private_used = any(u.private for u in self.units)
        self.report["data_tiers"] = {"private_data_used": private_used, "text": both("tiers.private_used" if private_used else "tiers.public_only")}
        self.report["assumptions"] = self.assumptions
        self.report["available_breakouts"] = getattr(self, "available_breakouts", {})
        errors = sum(1 for n in self.notes if n.severity == ERROR)
        warnings = sum(1 for n in self.notes if n.severity == WARNING)
        self.report["status"] = self.report["completeness"]["status"]
        self.report["summary"] = {"errors": errors, "warnings": warnings, "notes": len(self.notes) - errors - warnings, "complete": self.report["status"] == "complete",
                                  "reference_design_ok": self.report["export"]["reference_design_ok"]}
        self.report["findings"] = [n.as_dict() for n in self.notes]
        self.report["legal_notice"] = both("legal.notice")
        return Design(mission, self.report, self.notes, self.builds, self.checks)


def configure(cat: Catalogue, mission: MissionProject | str | Path, params: Parameters | None = None) -> Design:
    """Run the configurator on a mission (a model, or the path of a ``gencube.mission/1`` file)."""
    if not isinstance(mission, MissionProject):
        mission = cat.load_file(mission, "gencube.mission/1")
    return _Run(cat, mission, params or Parameters()).run()
