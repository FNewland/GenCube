"""PartRecord: one catalogue part (schema ``gencube.part/1``).

Tables keyed by a name (pins, connectors, ports, options) are mappings, so that a
private overlay can add or replace one entry without repeating the rest.
"""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import Field, field_validator, model_validator

from .values import LocalText, Model, Provenance, Range, Value
from .vocab import (
    BusType,
    Category,
    DataGroup,
    Direction,
    ExportStatus,
    Fitted,
    Fitting,
    GroundingClass,
    GroupState,
    HowToObtain,
    InhibitKind,
    MechanicalAdapterKind,
    PortClass,
    SignalFunction,
    ThermalClass,
)

PART_SCHEMA = "gencube.part/1"
ID_PATTERN = r"^[a-z0-9]+([._-][a-z0-9]+)*$"
STACK_PIN_PATTERN = re.compile(r"^H[12]-([1-9]|[1-4][0-9]|5[0-2])$")


def slugify(text: str) -> str:
    """Make an id slug: lower case, digits, dots and hyphens."""
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "unnamed"


def stack_pin_names() -> list[str]:
    """The 104 stack pin names in order: H1-1 .. H1-52, H2-1 .. H2-52."""
    return [f"H{h}-{n}" for h in (1, 2) for n in range(1, 53)]


class Identity(Model):
    vendor: str = Field(description="Maker or project name.")
    model: str = Field(description="Product name as the maker writes it.")
    variant: str | None = Field(None, description="Ordered variant that changes the interface.")
    revision: str | None = Field(None, description="Hardware revision the record describes.")
    url: str | None = Field(None, description="Product or repository page.")


class PinAssignment(Provenance):
    """One pin of a connector."""

    function: SignalFunction = Field(description="What the pin does, from the controlled list.")
    vendor_name: str | None = Field(None, description="Signal name exactly as the source writes it.")
    direction: Direction = Field(Direction.unknown, description="Seen from the board; out on a power pin means the board feeds the rail.")
    level: str | None = Field(None, description="Logic or supply level as stated by the source (3V3, 5V, VBAT...).")
    voltage: Range | None = Field(None, description="Voltage range on the pin, in volts.")
    current_limit: Value | None = Field(None, description="Largest current the pin or its channel may carry, in amperes.")
    fitting: Fitting = Field(Fitting.unknown, description="fixed, or optional when the connection depends on an order option or link.")
    option: str | None = Field(None, description="Name of the option-sheet entry that controls this pin.")
    channel: str | None = Field(None, description="Channel or bus instance label (switched output 3, UART 1).")


class StackConnector(Model):
    """The PC/104-style stack connector H1/H2."""

    type: Literal["PC104-H1H2", "none", "other", "unknown"] = Field("unknown", description="PC104-H1H2 for the 2 x 52 pin CubeSat stack connector; none when the part has no stack connector.")
    part_number: str | None = Field(None, description="Connector part number fitted.")
    stack_through: bool | None = Field(None, description="True when the pins pass through to the board below.")
    height_mm: Value | None = Field(None, description="Connector body height above the board.")
    pins: dict[str, PinAssignment] = Field(default_factory=dict, description="Pin table keyed by H1-1 .. H2-52. Pins left out are not stated by the source.")

    @field_validator("pins")
    @classmethod
    def _pin_names(cls, pins: dict[str, PinAssignment]) -> dict[str, PinAssignment]:
        bad = [p for p in pins if not STACK_PIN_PATTERN.match(p)]
        if bad:
            raise ValueError(f"stack pin names must be H1-1..H2-52, got {bad}")
        return pins


class Connector(Model):
    """Any connector other than the stack connector."""

    function: str | None = Field(None, description="What the connector is for.")
    type: str | None = Field(None, description="Connector family and pin count.")
    part_number: str | None = Field(None, description="Part number on the unit.")
    mate: str | None = Field(None, description="Mating part number.")
    pins: dict[str, PinAssignment] = Field(default_factory=dict, description="Pin table keyed by the pin number or wire colour the source uses.")
    note: str | None = Field(None, description="Remark, such as a pin table the source gives only in prose.")


class Port(Model):
    """A functional interface of the part, assigned to a port class."""

    port_class: PortClass = Field(description="One of the ten port classes of data/port_classes.yaml.")
    connector: str | None = Field(None, description="Key of the connector in connectors, or stack.")
    description: str | None = Field(None, description="What the port connects to.")
    front_end: str | None = Field(None, description="For class P5: current or voltage output.")


class OptionChoice(Model):
    description: LocalText | None = Field(None, description="What ordering this choice changes.")
    patch: dict[str, Any] = Field(default_factory=dict, description="Partial part record merged onto the record when the choice is taken; null removes a key.")


class Option(Model):
    """One entry of the option sheet: an order-time or link choice that changes pins, addresses or voltages."""

    description: LocalText | None = Field(None, description="What the option selects.")
    choices: dict[str, OptionChoice] = Field(description="Choices by name.")
    default: str | None = Field(None, description="Choice assumed when a design names none. null when the source gives no default.")

    @model_validator(mode="after")
    def _default_exists(self) -> "Option":
        if self.default is not None and self.default not in self.choices:
            raise ValueError(f"default {self.default!r} is not one of the choices")
        return self


class Supply(Model):
    """A supply the part needs."""

    name: str = Field(description="Supply name as the source writes it.")
    rail: SignalFunction | None = Field(None, description="Backbone rail it is normally fed from, when known.")
    voltage: Range | None = Field(None, description="Accepted input range in volts.")
    current_max: Value | None = Field(None, description="Largest input current in amperes.")
    connector: str | None = Field(None, description="Connector key, or stack.")


class Output(Model):
    """A supply the part provides."""

    name: str = Field(description="Output name as the source writes it.")
    rail: SignalFunction | None = Field(None, description="Backbone rail it feeds, when it feeds one.")
    voltage: Range | None = Field(None, description="Output voltage range in volts.")
    current_limit: Value | None = Field(None, description="Current limit or trip point in amperes.")
    switched: bool | None = Field(None, description="True when the output can be commanded on and off.")
    channels: int | None = Field(None, description="Number of identical channels this entry stands for.")


class Power(Model):
    supplies: list[Supply] = Field(default_factory=list, description="Supplies the part needs.")
    outputs: list[Output] = Field(default_factory=list, description="Supplies the part provides.")
    loads: dict[str, Value] = Field(default_factory=dict, description="Power drawn by mode name, in watts.")


class Bus(Model):
    """One data bus connection of the part."""

    type: BusType = Field(description="Bus type.")
    instance: Literal["A", "B"] | None = Field(None, description="Backbone bus instance for I2C and CAN on the stack.")
    connector: str | None = Field(None, description="Connector key, or stack.")
    address: Value | None = Field(None, description="I2C address (7-bit), as a number.")
    node_id: Value | None = Field(None, description="CAN or CSP node id.")
    bitrate: Value | None = Field(None, description="Bit rate in bit/s.")
    settings: str | None = Field(None, description="UART settings such as 115200 8N1.")
    pullups: Fitted = Field(Fitted.unknown, description="I2C pull-up set on this board.")
    pullup_ohm: Value | None = Field(None, description="Pull-up resistance.")
    termination: Fitted = Field(Fitted.unknown, description="CAN or RS-4xx terminator on this board.")
    protocol: str | None = Field(None, description="Higher-layer protocol name as the source states it (CSP, NSP...).")
    note: str | None = Field(None, description="Remark.")


class Mechanical(Model):
    size_mm: Value | None = Field(None, description="Outline as [x, y, z] in millimetres.")
    hole_pattern: str | None = Field(None, description="Id of the mounting hole pattern (pc104 for the four-hole stack pattern).")
    mounting: str | None = Field(None, description="How a unit that is not a stack board mounts.")
    mass: Value | None = Field(None, description="Mass in grams.")
    height_above_mm: Value | None = Field(None, description="Tallest component above the board.")
    height_below_mm: Value | None = Field(None, description="Tallest component below the board.")
    cog_mm: Value | None = Field(None, description="Centre of gravity as [x, y, z], when the maker gives it.")
    drawing: str | None = Field(None, description="Name of the drawing or CAD file that holds the outline.")
    adapter_kind: MechanicalAdapterKind | None = Field(None, description="For category mechanical_adapter: which of the four adapter kinds.")
    joins: list[str] = Field(default_factory=list, description="For category mechanical_adapter: ids of the interface patterns it joins.")


class Thermal(Model):
    operating: Range | None = Field(None, description="Operating temperature range in degC.")
    survival: Range | None = Field(None, description="Non-operating temperature range in degC.")
    dissipation: dict[str, Value] = Field(default_factory=dict, description="Heat dissipated by mode name, in watts.")
    thermal_class: ThermalClass = Field(ThermalClass.unknown, description="Thermal interface class T0 to T4.")


class MountingHoleTie(Provenance):
    tie: str | None = Field(None, description="How the mounting holes connect to 0 V, in the maker's words.")
    resistance_ohm: float | None = Field(None, description="Resistance from holes to 0 V.")
    capacitance_nf: float | None = Field(None, description="Capacitance from holes to 0 V.")
    option: str | None = Field(None, description="Order option that changes the tie.")


class Grounding(Model):
    grounding_class: GroundingClass = Field(GroundingClass.unknown, description="Grounding class of the part.")
    mounting_holes: MountingHoleTie | None = Field(None, description="Mounting-hole tie details.")
    note: str | None = Field(None, description="Remark.")


class Inhibit(Provenance):
    """How one kill, remove-before-flight or separation switch is wired on the part."""

    kind: InhibitKind = Field(description="Which switch.")
    wiring: LocalText | None = Field(None, description="What the switch breaks or closes.")
    connector: str | None = Field(None, description="Connector key, or stack.")
    pins: list[str] = Field(default_factory=list, description="Pins the switch connects to.")


class ExportControl(Provenance):
    status: ExportStatus = Field(ExportStatus.unknown, description="Export-control status as far as it is known.")
    basis: str | None = Field(None, description="Regulation, list entry or vendor statement the status rests on.")


class Heritage(Model):
    trl: Value | None = Field(None, description="Technology readiness level stated by the maker.")
    missions: list[str] = Field(default_factory=list, description="Missions the part has flown on, as stated by sources.")
    note: str | None = Field(None, description="Remark.")


class Commercial(Model):
    price: Value | None = Field(None, description="List price with its currency as unit.")
    lead_time_weeks: Value | None = Field(None, description="Lead time in weeks.")
    url: str | None = Field(None, description="Where the price was read.")


class UploadItem(Model):
    """One thing a user has to upload before the data group is complete."""

    item: str = Field(description="What is missing, as a short key or phrase (stack pin table, I2C address).")
    vendor_document: str | None = Field(None, description="Title of the vendor document that holds it.")
    how_to_obtain: HowToObtain = Field(HowToObtain.unknown, description="How a user can get that document.")
    note: LocalText | None = Field(None, description="Remark for the user.")


class GroupStatus(Model):
    status: GroupState = Field(description="complete, partial, missing or not_applicable.")
    needs_upload: list[UploadItem] = Field(default_factory=list, description="What to upload, and the document that holds it.")


def _missing() -> GroupStatus:
    return GroupStatus(status=GroupState.missing)


class Completeness(Model):
    """Status of each data group of a part."""

    pins: GroupStatus = Field(default_factory=_missing, description="Connector pin tables.")
    electrical_limits: GroupStatus = Field(default_factory=_missing, description="Voltage ranges and current limits.")
    grounding: GroupStatus = Field(default_factory=_missing, description="Grounding class and mounting-hole tie.")
    command_set: GroupStatus = Field(default_factory=_missing, description="Command and telemetry protocol.")
    mechanical_drawing: GroupStatus = Field(default_factory=_missing, description="Outline, holes and component heights.")
    thermal_limits: GroupStatus = Field(default_factory=_missing, description="Temperature ranges and dissipation.")
    inhibits: GroupStatus = Field(default_factory=_missing, description="Switch wiring.")

    def group(self, group: DataGroup | str) -> GroupStatus:
        return getattr(self, str(group))


class PartRecord(Model):
    """One catalogue part."""

    schema_: Literal["gencube.part/1"] = Field(PART_SCHEMA, alias="schema", description="Schema name and version.")
    id: str = Field(pattern=ID_PATTERN, description="Unique slug of the part (and variant) in the catalogue.")
    identity: Identity = Field(description="Maker, model, variant, revision.")
    category: Category = Field(description="Part category from the closed list.")
    summary: LocalText | None = Field(None, description="One line on what the part is.")
    open_hardware: bool = Field(False, description="True when the design files are published under an open licence.")
    licence: str | None = Field(None, description="Licence of the design, for open hardware.")
    provenance: Provenance = Field(default_factory=Provenance, description="Default source, confidence and tier of every value in the record.")
    options: dict[str, Option] = Field(default_factory=dict, description="Option sheet.")
    stack: StackConnector = Field(default_factory=StackConnector, description="Stack connector and its pin table.")
    connectors: dict[str, Connector] = Field(default_factory=dict, description="Other connectors by reference designator.")
    ports: dict[str, Port] = Field(default_factory=dict, description="Functional ports by name, each with a port class.")
    power: Power = Field(default_factory=Power, description="Supplies, outputs and loads by mode.")
    buses: list[Bus] = Field(default_factory=list, description="Data buses with addresses and settings.")
    mechanical: Mechanical = Field(default_factory=Mechanical, description="Outline, holes, mass, heights.")
    thermal: Thermal = Field(default_factory=Thermal, description="Temperature ranges, dissipation and thermal class.")
    grounding: Grounding = Field(default_factory=Grounding, description="Grounding class and hole tie.")
    inhibits: list[Inhibit] = Field(default_factory=list, description="Switch wiring.")
    protocol: str | None = Field(None, description="Id of the UnitProtocol that describes the command set.")
    export_control: ExportControl = Field(default_factory=ExportControl, description="Export-control status and its basis.")
    heritage: Heritage = Field(default_factory=Heritage, description="Flight heritage.")
    commercial: Commercial = Field(default_factory=Commercial, description="Price and lead time.")
    completeness: Completeness = Field(default_factory=Completeness, description="Status per data group and what to upload.")
    notes: list[str] = Field(default_factory=list, description="Remarks that fit nowhere else.")

    model_config = {**Model.model_config, "populate_by_name": True}

    @model_validator(mode="after")
    def _port_connectors_exist(self) -> "PartRecord":
        for name, port in self.ports.items():
            if port.connector and port.connector != "stack" and port.connector not in self.connectors:
                raise ValueError(f"port {name!r} names connector {port.connector!r}, which the record does not define")
        return self
