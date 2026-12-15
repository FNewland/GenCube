"""BackboneProfile (schema ``gencube.profile/1``) and the port-class table."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator

from .part import ID_PATTERN, STACK_PIN_PATTERN
from .values import LocalText, Model, Provenance, Range, Value
from .vocab import Decision, PortClass, SignalFunction, SizeClass

PROFILE_SCHEMA = "gencube.profile/1"
PORT_CLASSES_SCHEMA = "gencube.port_classes/1"


class ProfilePin(Model):
    function: SignalFunction = Field(description="Function of the pin on the backbone.")
    pass_through: bool = Field(True, description="True when the pin passes between boards. Every pin not listed is open.")
    note: str | None = Field(None, description="Remark.")


class Parameter(Provenance):
    """A profile parameter that may still be undecided."""

    status: Decision = Field(description="decided or undecided.")
    value: float | str | None = Field(None, description="The chosen value; null while undecided.")
    unit: str | None = Field(None, description="Unit of the value.")
    candidates: list[float | str] = Field(default_factory=list, description="Values under consideration.")


class Electrical(Model):
    pin_current_max: Value = Field(description="Current assumed per stack pin in amperes, with its source and confidence.")
    rails: dict[SignalFunction, Range] = Field(default_factory=dict, description="Voltage range of each backbone rail in volts.")


class BusRules(Model):
    can_terminators_per_bus: int = Field(description="Terminators each CAN bus must have.")
    i2c_pullup_sets_per_bus: int = Field(description="Pull-up sets each I2C bus must have.")


class LinkSignal(Model):
    """A signal carried between short stacks by harness or mapping backplane."""

    function: str = Field(description="Signal or signal group (a SignalFunction name, or a group such as DEBUG_PORT).")
    description: LocalText | None = Field(None, description="What it is for.")
    pins_decided: bool = Field(False, description="True once connector and pins are fixed.")


class Hole(Model):
    x: float = Field(description="x in mm from the board corner away from the connector, along the 90.17 mm edge.")
    y: float = Field(description="y in mm from the same corner.")


class ProfileMechanical(Provenance):
    outline_mm: list[float] = Field(description="Board outline [x, y] in millimetres.")
    hole_pattern: str = Field(description="Id of the hole pattern.")
    holes: list[Hole] = Field(description="Hole centres.")
    hole_diameter_mm: float = Field(description="Drill diameter.")
    rod: str = Field(description="Rod size of the stack cage.")
    connector_note: str | None = Field(None, description="Position of the H1/H2 connector.")


class BackboneProfile(Model):
    schema_: Literal["gencube.profile/1"] = Field(PROFILE_SCHEMA, alias="schema", description="Schema name and version.")
    id: str = Field(description="Profile id: GC-A or GC-B.")
    name: LocalText = Field(description="Name shown to users.")
    sizes: list[SizeClass] = Field(description="Spacecraft sizes the profile serves.")
    architecture: Literal["stack", "linked_stacks"] = Field(description="stack: one PC/104 stack. linked_stacks: short stacks joined by harness or mapping backplane.")
    provenance: Provenance = Field(default_factory=Provenance, description="Default provenance of the profile's values.")
    pins: dict[str, ProfilePin] = Field(description="Core pins of the stack connector. Pins not listed are open and never pass between boards.")
    default_pin_state: Literal["open"] = Field("open", description="State of every pin not listed.")
    link_signals: list[LinkSignal] = Field(default_factory=list, description="Signals carried between stacks (linked_stacks only).")
    electrical: Electrical = Field(description="Electrical limits.")
    bus_rules: BusRules = Field(description="Terminator and pull-up counts.")
    board_pitch: Parameter = Field(description="Board-to-board pitch of the stack cage in millimetres.")
    battery_voltage_class: Parameter = Field(description="Battery bus voltage class.")
    mechanical: ProfileMechanical = Field(description="Board outline and hole pattern.")
    notes: list[str] = Field(default_factory=list, description="Remarks.")

    model_config = {**Model.model_config, "populate_by_name": True}

    @field_validator("pins")
    @classmethod
    def _pin_names(cls, pins):
        bad = [p for p in pins if not STACK_PIN_PATTERN.match(p)]
        if bad:
            raise ValueError(f"profile pin names must be H1-1..H2-52, got {bad}")
        return pins


class PortClassDef(Model):
    name: dict[str, str] = Field(description="Name by language.")
    definition: dict[str, str] = Field(description="Electrical definition by language.")
    platform_port: dict[str, str] = Field(description="What the platform side provides, by language.")
    signals: list[SignalFunction] = Field(default_factory=list, description="Signal functions a port of this class normally carries.")


class PortClassTable(Model):
    schema_: Literal["gencube.port_classes/1"] = Field(PORT_CLASSES_SCHEMA, alias="schema", description="Schema name and version.")
    provenance: Provenance = Field(default_factory=Provenance, description="Where the class definitions come from.")
    classes: dict[PortClass, PortClassDef] = Field(description="The ten classes.")

    model_config = {**Model.model_config, "populate_by_name": True}
