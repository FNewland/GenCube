"""Stack conflict checker.

Given a backbone profile and the boards of one stack (with their option choices),
report for every pin whether the boards agree, where they conflict, which boards
break the profile's core, bus address and termination problems, grounding hazards,
and which adapter blank each board needs with the pins to leave open.

Findings carry an i18n key and parameters; :func:`format_result` renders them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations

from .adapter import AdapterBuild, PinMap
from .completeness import STACK_CHECK_GROUPS, DesignCompleteness, design_completeness, format_design
from .i18n import t
from .options import apply_options
from .part import PartRecord, PinAssignment, stack_pin_names
from .profile import BackboneProfile
from .store import Catalogue
from .values import Provenance
from .vocab import (
    AdapterBlank,
    BusType,
    Category,
    Confidence,
    Direction,
    Fitted,
    Fitting,
    GroundingClass,
    SignalFunction,
    function_class,
    function_kind,
    may_be,
)

ERROR, WARNING, INFO = "error", "warning", "info"

#: Pin states, from best to worst.
UNUSED, SINGLE, AGREE, AGREE_CLASS, CONFLICT, CORE_VIOLATION = "unused", "single", "agree", "agree_class", "conflict", "core_violation"


@dataclass
class Finding:
    code: str            # i18n key is check.<code>
    severity: str        # error | warning | info
    params: dict = field(default_factory=dict)
    pin: str | None = None
    parts: tuple[str, ...] = ()

    def message(self, lang: str = "en") -> str:
        # a parameter written "@key" is itself a catalogue key
        params = {k: t(v[1:], lang) if isinstance(v, str) and v.startswith("@") else v for k, v in self.params.items()}
        return t(f"check.{self.code}", lang, **params)


@dataclass
class PinReport:
    pin: str
    core_function: SignalFunction | None
    users: dict[str, PinAssignment]  # board label -> assignment (NC left out)
    state: str
    findings: list[Finding] = field(default_factory=list)


@dataclass
class AdapterProposal:
    board: str
    part: str
    blank: AdapterBlank
    blocked_pins: list[str]   # every board pin the adapter leaves open
    hazard_pins: list[str]    # the blocked pins that would do harm if they passed
    mapped_pins: list[str]    # core pins passed straight through
    remapped: dict[str, str] = field(default_factory=dict)  # open board pin -> backbone pin it is linked to instead
    confirm_pins: list[str] = field(default_factory=list)   # mapped pins whose function the source leaves half-stated


@dataclass
class StackCheckResult:
    profile: str
    boards: list[str]
    pins: dict[str, PinReport]
    findings: list[Finding]
    adapters: dict[str, AdapterProposal]
    completeness: DesignCompleteness

    @property
    def incomplete(self) -> bool:
        return not self.completeness.complete

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == ERROR]

    def codes(self) -> set[str]:
        return {f.code for f in self.findings}


def blank_for(category: Category) -> AdapterBlank:
    """Which of the three blanks a board of this category takes."""
    if category in (Category.eps, Category.battery):
        return AdapterBlank.power_system
    if category == Category.obc:
        return AdapterBlank.computer
    return AdapterBlank.load_board


def _voltage_clash(a: PinAssignment, b: PinAssignment) -> bool:
    """True when both pins state a voltage range and the ranges do not overlap."""
    if a.voltage is None or b.voltage is None or not (a.voltage.known and b.voltage.known):
        return False
    return a.voltage.max < b.voltage.min or b.voltage.max < a.voltage.min


def _pair_conflict(a: PinAssignment, b: PinAssignment) -> str | None:
    """Return the conflict code for two boards on one pin, or None when they can share it."""
    ka, kb = function_kind(a.function), function_kind(b.function)
    kinds = {ka, kb}
    if kinds == {"power", "ground"}:
        return "power_vs_ground"
    if kinds == {"power", "signal"}:
        return "power_vs_signal"
    if kinds == {"ground", "signal"}:
        return "ground_vs_signal"
    if ka == kb == "power":
        if a.function != b.function or _voltage_clash(a, b):
            return "voltage_mismatch"
        if a.direction == b.direction == Direction.out:
            return "two_drivers"
        return None
    if ka == kb == "ground":
        return None
    if may_be(a.function, b.function) or may_be(b.function, a.function):
        return None  # reported by the caller as needing confirmation
    if function_class(a.function) != function_class(b.function):
        return "function_mismatch"
    if a.direction == b.direction == Direction.out:
        return "two_drivers"
    return None


def check_boards(profile: BackboneProfile, boards: list[tuple[str, PartRecord]], completeness: DesignCompleteness | None = None) -> StackCheckResult:
    """Check boards that are already resolved (options applied). ``boards`` is a list of (label, part)."""
    findings: list[Finding] = []
    pins: dict[str, PinReport] = {}
    hazards: dict[str, set[str]] = {label: set() for label, _ in boards}
    confirm: dict[str, set[str]] = {label: set() for label, _ in boards}

    for pin in stack_pin_names():
        core = profile.pins.get(pin)
        users = {
            label: part.stack.pins[pin]
            for label, part in boards
            if pin in part.stack.pins and function_kind(part.stack.pins[pin].function) != "none"
        }
        report = PinReport(pin, core.function if core else None, users, UNUSED)
        if users:
            report.state = SINGLE if len(users) == 1 else AGREE
        if core:
            for label, pa in users.items():
                if pa.function == core.function:
                    continue
                if may_be(pa.function, core.function):
                    # the source names the bus and not the line: neither agreement nor conflict until someone reads the document
                    report.state = max(report.state, AGREE_CLASS, key=_rank)
                    confirm[label].add(pin)
                    report.findings.append(
                        Finding("needs_confirmation", WARNING, dict(pin=pin, board=label, function=str(pa.function), vendor=pa.vendor_name or "-", core=str(core.function)), pin, (label,))
                    )
                elif function_class(pa.function) == function_class(core.function):
                    report.state = max(report.state, AGREE_CLASS, key=_rank)
                    report.findings.append(
                        Finding("core_class_only", INFO, dict(pin=pin, board=label, function=str(pa.function), core=str(core.function)), pin, (label,))
                    )
                else:
                    report.state = CORE_VIOLATION
                    hazards[label].add(pin)
                    report.findings.append(
                        Finding("core_violation", ERROR, dict(pin=pin, board=label, function=str(pa.function), vendor=pa.vendor_name or "-", core=str(core.function)), pin, (label,))
                    )
                    if core.function in (SignalFunction.I2C_B_SDA, SignalFunction.I2C_B_SCL):
                        # owner ruling: the redundant I2C bus keeps these pins, so the board is the one that adapts
                        report.findings.append(
                            Finding("i2c_b_adapter", WARNING, dict(pin=pin, board=label, function=str(pa.function), vendor=pa.vendor_name or "-", core=str(core.function)), pin, (label,))
                        )
            rail = profile.electrical.rails.get(core.function)
            if rail is not None and rail.known:
                for label, pa in users.items():
                    if pa.function != core.function or pa.voltage is None or not pa.voltage.known:
                        continue
                    feeds = pa.direction == Direction.out
                    ok = rail.contains(pa.voltage) if feeds else pa.voltage.contains(rail)
                    if not ok:
                        hazards[label].add(pin)
                        report.state = max(report.state, CONFLICT, key=_rank)
                        report.findings.append(
                            Finding(
                                "rail_voltage_out" if feeds else "rail_voltage_in",
                                ERROR,
                                dict(pin=pin, board=label, rail=str(core.function), lo=pa.voltage.min, hi=pa.voltage.max, rlo=rail.min, rhi=rail.max),
                                pin,
                                (label,),
                            )
                        )
        for (la, a), (lb, b) in combinations(users.items(), 2):
            if core:
                # on a core pin each board is judged against the profile (above); between boards only a second driver matters
                both_conform = a.function == core.function == b.function
                code = "two_drivers" if both_conform and a.direction == b.direction == Direction.out else None
            else:
                code = _pair_conflict(a, b)
            if code is None and not core and a.function != b.function and (may_be(a.function, b.function) or may_be(b.function, a.function)):
                report.state = max(report.state, AGREE_CLASS, key=_rank)
                report.findings.append(
                    Finding("needs_confirmation_pair", WARNING, dict(pin=pin, a=la, b=lb, fa=str(a.function), fb=str(b.function), va=a.vendor_name or "-", vb=b.vendor_name or "-"), pin, (la, lb))
                )
                continue
            if code is None:
                if a.function != b.function and report.state == AGREE:
                    report.state = AGREE_CLASS
                continue
            if core and code == "two_drivers" and function_kind(a.function) == "power":
                # two sources on a core rail: reported once, below, as a rail finding
                report.findings.append(Finding("two_rail_sources", WARNING, dict(pin=pin, a=la, b=lb, rail=str(core.function)), pin, (la, lb)))
                continue
            report.state = max(report.state, CONFLICT, key=_rank)
            hazards[la].add(pin)
            hazards[lb].add(pin)
            report.findings.append(
                Finding(code, ERROR, dict(pin=pin, a=la, b=lb, fa=str(a.function), fb=str(b.function), va=a.vendor_name or "-", vb=b.vendor_name or "-"), pin, (la, lb))
            )
        pins[pin] = report
        findings.extend(report.findings)

    findings += _bus_findings(profile, boards)
    findings += _grounding_findings(boards)

    adapters = {}
    for label, part in boards:
        used = [p for p in stack_pin_names() if p in part.stack.pins and function_kind(part.stack.pins[p].function) != "none"]
        mapped = [p for p in used if p in profile.pins and p not in hazards[label]]
        blocked = [p for p in used if p not in mapped]
        blank = blank_for(part.category) if blocked else AdapterBlank.none
        adapters[label] = AdapterProposal(
            label, part.id, blank, blocked, sorted(hazards[label], key=stack_pin_names().index), mapped, _remap(profile, part, mapped, blocked),
            sorted(confirm[label], key=stack_pin_names().index),
        )
        if part.stack.type == "PC104-H1H2" and not used:
            findings.append(Finding("no_pin_table", WARNING, dict(board=label), None, (label,)))
        elif blocked:
            findings.append(
                Finding("adapter_needed", INFO, dict(board=label, blank=f"@blank.{blank}", count=len(blocked), hazards=len(hazards[label])), None, (label,))
            )

    if completeness is None:
        completeness = DesignCompleteness(True, [], [])
    if not completeness.complete:
        findings.append(Finding("incomplete", WARNING, dict(count=len(completeness.uploads))))
    return StackCheckResult(profile.id, [label for label, _ in boards], pins, findings, adapters, completeness)


def _remap(profile: BackboneProfile, part: PartRecord, mapped: list[str], blocked: list[str]) -> dict[str, str]:
    """Propose links for core functions the board carries on other pins.

    Where a board has a core function (a rail, ground, a bus line) only on pins away
    from the profile's position, the adapter links those pins to the backbone pins of
    that function. A function the board already has in the right place is left alone.
    """
    in_place = {part.stack.pins[p].function for p in mapped}
    targets: dict[SignalFunction, list[str]] = {}
    for pin, core in profile.pins.items():
        targets.setdefault(core.function, []).append(pin)
    links: dict[str, str] = {}
    used: dict[SignalFunction, int] = {}
    for pin in blocked:
        function = part.stack.pins[pin].function
        if function in targets and function not in in_place and pin not in profile.pins:
            n = used.get(function, 0)
            links[pin] = targets[function][n % len(targets[function])]
            used[function] = n + 1
    return links


_ORDER = [UNUSED, SINGLE, AGREE, AGREE_CLASS, CONFLICT, CORE_VIOLATION]


def _rank(state: str) -> int:
    return _ORDER.index(state)


def _bus_findings(profile: BackboneProfile, boards: list[tuple[str, PartRecord]]) -> list[Finding]:
    out: list[Finding] = []
    core_functions = {p.function for p in profile.pins.values()}
    instances = {
        (BusType.i2c, "A"): SignalFunction.I2C_A_SDA in core_functions,
        (BusType.i2c, "B"): SignalFunction.I2C_B_SDA in core_functions,
        (BusType.can, "A"): SignalFunction.CAN_A_L in core_functions,
        (BusType.can, "B"): SignalFunction.CAN_B_L in core_functions,
    }
    for (bus_type, instance), on_backbone in instances.items():
        members = [
            (label, bus)
            for label, part in boards
            for bus in part.buses
            if bus.type == bus_type and (bus.instance or "A") == instance and (bus.connector in (None, "stack"))
        ]
        if not members:
            continue
        name = f"{bus_type.value.upper()}-{instance}"
        if not on_backbone:
            out.append(Finding("bus_not_in_profile", WARNING, dict(bus=name, boards=", ".join(sorted({m[0] for m in members})), profile=profile.id)))
            continue
        ids: dict[object, list[str]] = {}
        for label, bus in members:
            ident = bus.address if bus_type == BusType.i2c else bus.node_id
            if ident is None or not ident.known:
                out.append(Finding("i2c_address_unknown" if bus_type == BusType.i2c else "can_id_unknown", WARNING, dict(bus=name, board=label), None, (label,)))
                continue
            ids.setdefault(ident.value, []).append(label)
        for ident, labels in ids.items():
            if len(labels) > 1:
                shown = f"0x{ident:02X}" if bus_type == BusType.i2c and isinstance(ident, int) else str(ident)
                code = "i2c_clash" if bus_type == BusType.i2c else "can_id_clash"
                out.append(Finding(code, ERROR, dict(bus=name, ident=shown, boards=", ".join(labels)), None, tuple(labels)))
        state = [(label, bus.pullups if bus_type == BusType.i2c else bus.termination) for label, bus in members]
        fitted = [label for label, s in state if s == Fitted.fitted]
        unsure = [label for label, s in state if s in (Fitted.unknown, Fitted.optional)]
        need = profile.bus_rules.i2c_pullup_sets_per_bus if bus_type == BusType.i2c else profile.bus_rules.can_terminators_per_bus
        what = "pullups" if bus_type == BusType.i2c else "terminators"
        params = dict(bus=name, count=len(fitted), need=need, boards=", ".join(fitted) or "-", unsure=", ".join(unsure) or "-")
        if len(fitted) > need:
            out.append(Finding(f"{what}_too_many", ERROR, params))
        elif len(fitted) < need and not unsure:
            out.append(Finding(f"{what}_too_few", ERROR, params))
        elif unsure:
            out.append(Finding(f"{what}_unsure", WARNING, params))
        else:
            out.append(Finding(f"{what}_ok", INFO, params))
    return out


def _grounding_findings(boards: list[tuple[str, PartRecord]]) -> list[Finding]:
    out: list[Finding] = []
    by_class: dict[GroundingClass, list[tuple[str, PartRecord]]] = {}
    for label, part in boards:
        by_class.setdefault(part.grounding.grounding_class, []).append((label, part))
    hard = by_class.get(GroundingClass.hard_tied, [])
    if len(hard) > 1:
        out.append(Finding("ground_multiple_hard", ERROR, dict(boards=", ".join(l for l, _ in hard)), None, tuple(l for l, _ in hard)))
    for label, part in hard:
        if part.category not in (Category.eps, Category.battery):
            out.append(Finding("ground_hard_not_eps", WARNING, dict(board=label), None, (label,)))
    for label, _ in by_class.get(GroundingClass.unknown, []):
        out.append(Finding("ground_unknown", WARNING, dict(board=label), None, (label,)))
    for label, _ in by_class.get(GroundingClass.rf, []):
        out.append(Finding("ground_rf", INFO, dict(board=label), None, (label,)))
    return out


def check_stack(cat: Catalogue, profile_id: str, selections: list[tuple[str, dict[str, str]]]) -> StackCheckResult:
    """Check a stack given as (part id, option choices) in stack order.

    Boards are labelled by part id; a part used twice gets ``#2``, ``#3`` suffixes.
    """
    profile = cat.profile(profile_id)
    boards: list[tuple[str, PartRecord]] = []
    seen: dict[str, int] = {}
    for part_id, options in selections:
        part = apply_options(cat.part(part_id), options)
        seen[part.id] = seen.get(part.id, 0) + 1
        label = part.id if seen[part.id] == 1 else f"{part.id}#{seen[part.id]}"
        boards.append((label, part))
    completeness = design_completeness(cat, [part_id for part_id, _ in selections], STACK_CHECK_GROUPS)
    return check_boards(profile, boards, completeness)


#: Backbone rails a board can draw its supply from.
RAIL_FUNCTIONS = {SignalFunction.P5V, SignalFunction.P3V3, SignalFunction.VBAT}
#: Boards that feed the rails; their own supply is not judged here.
SUPPLY_SOURCE_CATEGORIES = {Category.eps, Category.battery, Category.solar_panel}


def supply_state(part: PartRecord, connected_pins) -> tuple[str, list[str]]:
    """Whether a stack board gets a supply from the backbone, given the board pins that reach a backbone rail.

    Returns a state and the supply input pins concerned:

    * ``source``: the board feeds the rails (power system, battery); not judged.
    * ``unknown``: no pin table, so nothing can be said.
    * ``powered``: at least one supply input reaches a rail.
    * ``open_rail``: the pin table names 5 V, 3.3 V or battery inputs and none reaches a rail. The build is wrong.
    * ``open_unidentified``: the only supply pins are of function ``P_OTHER`` (rail not identified) and are left open.
    * ``no_supply_pin``: the pin table shows no supply input at all.
    """
    if part.category in SUPPLY_SOURCE_CATEGORIES:
        return "source", []
    pins = part.stack.pins if part.stack is not None else {}
    if not pins:
        return "unknown", []
    connected = set(connected_pins)
    supply = {name: a for name, a in pins.items() if function_kind(a.function) == "power" and a.function != SignalFunction.SW_OUT and a.direction != Direction.out}
    if any(name in connected for name in supply):
        return "powered", sorted(n for n in supply if n in connected)
    rails = sorted(n for n, a in supply.items() if a.function in RAIL_FUNCTIONS)
    if rails:
        return "open_rail", rails
    if supply:
        return "open_unidentified", sorted(supply)
    return "no_supply_pin", []


def proposal_to_build(proposal: AdapterProposal, profile: BackboneProfile, options: dict[str, str] | None = None) -> AdapterBuild:
    """Turn an adapter proposal into a draft AdapterBuild: core pins straight through, everything else open."""
    return AdapterBuild(
        id=f"{proposal.part}.{profile.id.lower()}",
        blank=proposal.blank,
        target_part=proposal.part,
        target_options=dict(options or {}),
        profile=profile.id,
        provenance=Provenance(confidence=Confidence.derived, note="Draft written by the stack check; not verified."),
        mapping=[PinMap(function=profile.pins[p].function, backbone_pin=p, board_pin=p) for p in proposal.mapped_pins]
        + [PinMap(function=profile.pins[b].function, backbone_pin=b, board_pin=p, link=f"L{i}") for i, (p, b) in enumerate(proposal.remapped.items(), 1)],
        blocked_pins=list(proposal.blocked_pins),
        checks_required=[
            {"en": "Check the board's pin table against the vendor document before the adapter is built.",
             "fr": "Vérifier le brochage de la carte par rapport au document du fabricant avant de fabriquer l'adaptateur."},
            {"en": "Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.",
             "fr": "Essai de continuité : chaque broche bloquée ouverte, chaque broche reliée connectée, aucun court-circuit entre voisines."},
        ] + ([
            {"en": f"Confirm in the vendor document which line each of these pins carries before the board is powered in the stack: {', '.join(proposal.confirm_pins)}.",
             "fr": f"Confirmer dans le document du fabricant quelle ligne porte chacune de ces broches avant de mettre la carte sous tension dans l'empilement : {', '.join(proposal.confirm_pins)}."},
        ] if proposal.confirm_pins else []),
    )


def format_result(result: StackCheckResult, lang: str = "en", all_pins: bool = False) -> str:
    """Render a result as text. ``all_pins`` lists every used pin; otherwise only pins with a problem."""
    lines = [t("check.title", lang, profile=result.profile, boards=", ".join(result.boards)), ""]
    counts: dict[str, int] = {}
    for report in result.pins.values():
        counts[report.state] = counts.get(report.state, 0) + 1
    lines.append(t("check.pins_header", lang))
    for state in _ORDER:
        lines.append("  " + t("check.count_line", lang, state=t(f"check.state.{state}", lang), count=counts.get(state, 0)))
    shown = [r for r in result.pins.values() if (all_pins and r.users) or r.state in (CONFLICT, CORE_VIOLATION)]
    for r in shown:
        users = "; ".join(f"{label}={pa.function}" + (f" ({pa.vendor_name})" if pa.vendor_name else "") for label, pa in r.users.items())
        core = f" [{r.core_function}]" if r.core_function else ""
        lines.append("  " + t("check.pin_line", lang, pin=r.pin, core=core, state=t(f"check.state.{r.state}", lang), users=users))
    lines += ["", t("check.findings_header", lang)]
    for severity in (ERROR, WARNING, INFO):
        for f in result.findings:
            if f.severity == severity:
                lines.append(f"  [{t(f'check.severity.{severity}', lang)}] {f.message(lang)}")
    lines += ["", t("check.adapters_header", lang)]
    for a in result.adapters.values():
        lines.append("  " + t("check.adapter_line", lang, board=a.board, blank=t(f"blank.{a.blank}", lang), blocked=len(a.blocked_pins), hazards=len(a.hazard_pins)))
        if a.hazard_pins:
            lines.append("      " + t("check.adapter_hazards", lang, pins=", ".join(a.hazard_pins)))
        if a.blocked_pins:
            lines.append("      " + t("check.adapter_blocked", lang, pins=", ".join(a.blocked_pins)))
        if a.confirm_pins:
            lines.append("      " + t("check.adapter_confirm", lang, pins=", ".join(a.confirm_pins)))
        if a.remapped:
            lines.append("      " + t("check.adapter_remapped", lang, pins=", ".join(f"{p}->{b}" for p, b in a.remapped.items())))
    lines += ["", format_design(result.completeness, lang)]
    return "\n".join(lines)
