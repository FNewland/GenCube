"""MissionProject (``gencube.mission/1``), PayloadContract (``gencube.payload_contract/1``)
and the bare stack list used by the conflict checker (``gencube.stack/1``).

The mission file is the single baseline of a mission. Everything downstream
(budgets, harness, adapters, flight software tables, filings) is generated from it.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .part import ID_PATTERN
from .values import LocalText, Model, Provenance, Range, Value
from .vocab import BusType, PortClass, SizeClass, ThermalClass

MISSION_SCHEMA = "gencube.mission/1"
CONTRACT_SCHEMA = "gencube.payload_contract/1"
STACK_SCHEMA = "gencube.stack/1"


class PayloadContract(Model):
    """What the platform offers a payload, for one size and profile."""

    schema_: Literal["gencube.payload_contract/1"] = Field(CONTRACT_SCHEMA, alias="schema", description="Schema name and version.")
    id: str = Field(pattern=ID_PATTERN, description="Contract id.")
    size: SizeClass = Field(description="Spacecraft size.")
    profile: str = Field(description="Backbone profile id.")
    provenance: Provenance = Field(default_factory=Provenance, description="Default provenance; assumed until derived by analysis.")
    volume_mm: Value = Field(description="Payload envelope [x, y, z] in millimetres.")
    mass_max: Value = Field(description="Largest payload mass in grams.")
    power: dict[str, Value] = Field(default_factory=dict, description="Power available per rail (P5V, P3V3, VBAT) in watts, orbit average.")
    power_peak: dict[str, Value] = Field(default_factory=dict, description="Peak power per rail in watts.")
    data_interfaces: list[PortClass] = Field(default_factory=list, description="Port classes offered to the payload.")
    thermal_class: ThermalClass = Field(ThermalClass.unknown, description="Thermal interface class offered.")
    fov_notes: LocalText | None = Field(None, description="Field-of-view and aperture notes.")
    notes: list[str] = Field(default_factory=list, description="Remarks.")

    model_config = {**Model.model_config, "populate_by_name": True}


class MissionIdentity(Model):
    name: str = Field(description="Mission name.")
    short_name: str | None = Field(None, description="Short name used in file names.")
    version: str = Field("0.1", description="Version of this baseline.")
    date: str | None = Field(None, description="Date of this baseline, YYYY-MM-DD.")
    description: LocalText | None = Field(None, description="One paragraph on the mission.")


class Orbit(Model):
    type: Literal["sso", "leo_inclined", "iss", "other", "undecided"] = Field("undecided", description="Orbit family.")
    altitude_km: Value | None = Field(None, description="Mean altitude.")
    inclination_deg: Value | None = Field(None, description="Inclination.")
    ltan: str | None = Field(None, description="Local time of ascending node for a sun-synchronous orbit.")
    lifetime_years: Value | None = Field(None, description="Planned mission life.")


class Launch(Model):
    baseline: Literal["rideshare_free_flyer", "iss_deployment", "other"] = Field("rideshare_free_flyer", description="Launch baseline. Version 1 covers the free-flyer rideshare.")
    provider: str | None = Field(None, description="Launch provider or broker; null until chosen.")
    deployer: str | None = Field(None, description="Deployer model; null until chosen.")
    qualification_route: Literal["fleet", "protoflight", "undecided"] = Field("fleet", description="fleet: one qualification unit, acceptance per flight unit.")
    date: str | None = Field(None, description="Planned launch date or quarter.")


class PayloadDefinition(Model):
    name: str = Field(description="Payload name.")
    contract: str = Field(description="Id of the PayloadContract the payload is designed against.")
    part: str | None = Field(None, description="Catalogue part id when the payload is a catalogue part.")
    description: LocalText | None = Field(None, description="What the payload does.")
    mass: Value | None = Field(None, description="Payload mass in grams.")
    volume_mm: Value | None = Field(None, description="Payload envelope [x, y, z].")
    power: dict[str, Value] = Field(default_factory=dict, description="Power drawn per rail in watts.")
    data_interfaces: list[PortClass] = Field(default_factory=list, description="Port classes the payload uses.")
    thermal_class: ThermalClass = Field(ThermalClass.unknown, description="Thermal class the payload needs.")
    fov_notes: LocalText | None = Field(None, description="Field-of-view needs.")


class SelectedPart(Model):
    """One catalogue part chosen for the mission."""

    designator: str = Field(pattern=ID_PATTERN, description="Name of this instance in the mission (eps, obc, rw-x). Mode tables and harness entries use it.")
    part: str = Field(description="Catalogue part id.")
    options: dict[str, str] = Field(default_factory=dict, description="Chosen option-sheet choices, option name to choice name.")
    stack: str | None = Field(None, description="Stack the part sits in (main for GC-A; a stack name for GC-B). null for a part outside the stacks.")
    position: int | None = Field(None, description="Position in the stack, 1 at the reference end.")
    slot: str | None = Field(None, description="Tray, panel or face for a part outside the stacks.")
    adapter: str | None = Field(None, description="Id of the AdapterBuild used.")
    quantity: int = Field(1, description="Number fitted.")
    note: str | None = Field(None, description="Remark.")


class HarnessChoice(Model):
    id: str = Field(description="Harness id.")
    from_: str = Field(alias="from", description="Source as designator or designator.port.")
    to: str = Field(description="Destination as designator or designator.port.")
    port_class: PortClass | None = Field(None, description="Port class of the link.")
    note: str | None = Field(None, description="Remark.")

    model_config = {**Model.model_config, "populate_by_name": True}


class Mode(Model):
    name: LocalText | None = Field(None, description="Mode name shown to users.")
    description: LocalText | None = Field(None, description="What the spacecraft does in the mode.")
    duty: Value | None = Field(None, description="Fraction of the orbit spent in the mode.")
    power_w: dict[str, Value] = Field(default_factory=dict, description="Power by designator in this mode, in watts. A part left out takes its recorded load for the mode.")


class Operations(Model):
    concept: LocalText | None = Field(None, description="Operations concept in a few sentences.")
    modes: dict[str, Mode] = Field(default_factory=dict, description="Mode table: mode id to its definition and power by unit.")
    initial_mode: str | None = Field(None, description="Mode after deployment.")

    @model_validator(mode="after")
    def _initial(self) -> "Operations":
        if self.initial_mode and self.initial_mode not in self.modes:
            raise ValueError(f"initial_mode {self.initial_mode!r} is not in the mode table")
        return self


class GroundStation(Model):
    name: str = Field(description="Station name.")
    latitude_deg: float | None = Field(None, description="Latitude.")
    longitude_deg: float | None = Field(None, description="Longitude.")
    altitude_m: float | None = Field(None, description="Altitude.")
    bands: list[str] = Field(default_factory=list, description="Bands the station serves.")
    operator: str | None = Field(None, description="Who runs it.")


class RadioLink(Model):
    """A frequency-plan placeholder. Values are requests until the regulator and IARU have answered."""

    id: str = Field(description="Link id.")
    radio: str | None = Field(None, description="Designator of the radio.")
    direction: Literal["uplink", "downlink", "both"] = Field(description="Direction.")
    band: str | None = Field(None, description="Band name (UHF, S, X).")
    service: str | None = Field(None, description="Radio service applied for.")
    frequency_mhz: Value | None = Field(None, description="Centre frequency; null until coordinated.")
    bandwidth_khz: Value | None = Field(None, description="Occupied bandwidth.")
    status: Literal["placeholder", "requested", "coordinated", "licensed"] = Field("placeholder", description="State of the assignment.")


class Regulatory(Model):
    route: Literal["canada_v1", "other", "undecided"] = Field("undecided", description="canada_v1: ISED, ITU through ISED, RSSSA, debris decision SMSE-009-26, IARU, launch provider package.")
    amateur_satellite_service: bool | None = Field(None, description="True when the mission applies in the amateur-satellite service.")
    remote_sensing: bool | None = Field(None, description="True when the mission carries a sensor that may need an RSSSA licence.")
    notes: list[str] = Field(default_factory=list, description="Remarks. Filings generated from this file are drafts for the regulator to assess.")


class MissionProject(Model):
    schema_: Literal["gencube.mission/1"] = Field(MISSION_SCHEMA, alias="schema", description="Schema name and version.")
    id: str = Field(pattern=ID_PATTERN, description="Mission id.")
    identity: MissionIdentity = Field(description="Name, version and date of the baseline.")
    language: Literal["en", "fr"] = Field("en", description="Language of generated documents.")
    size: SizeClass = Field(description="Spacecraft size.")
    custom_size: bool = Field(False, description="Must be true for 4U, which is a custom size.")
    profile: str = Field(description="Backbone profile id (GC-A for 1U to 3U, GC-B for 6U and 12U).")
    organisation: str | None = Field(None, description="Reference to the organisation profile (a file in the private store); never the details themselves.")
    orbit: Orbit = Field(default_factory=Orbit, description="Orbit.")
    launch: Launch = Field(default_factory=Launch, description="Launch baseline and provider.")
    payload: PayloadDefinition | None = Field(None, description="Payload definition against a PayloadContract.")
    parts: list[SelectedPart] = Field(default_factory=list, description="Selected parts with options and position.")
    harness: list[HarnessChoice] = Field(default_factory=list, description="Harness choices.")
    operations: Operations = Field(default_factory=Operations, description="Operations concept and mode table.")
    ground_stations: list[GroundStation] = Field(default_factory=list, description="Ground stations.")
    radio_plan: list[RadioLink] = Field(default_factory=list, description="Radio links and frequency-plan placeholders.")
    regulatory: Regulatory = Field(default_factory=Regulatory, description="Regulatory route.")
    notes: list[str] = Field(default_factory=list, description="Remarks.")

    model_config = {**Model.model_config, "populate_by_name": True}

    @model_validator(mode="after")
    def _consistency(self) -> "MissionProject":
        if self.size == SizeClass.U4 and not self.custom_size:
            raise ValueError("4U is a custom size: set custom_size: true")
        refs = [p.designator for p in self.parts]
        dup = sorted({r for r in refs if refs.count(r) > 1})
        if dup:
            raise ValueError(f"designators must be unique, repeated: {dup}")
        for mode_id, mode in self.operations.modes.items():
            unknown = sorted(set(mode.power_w) - set(refs) - {"payload"})
            if unknown:
                raise ValueError(f"mode {mode_id!r} gives power for unknown designators {unknown}")
        return self

    def stack_parts(self, stack: str | None = None) -> list[SelectedPart]:
        """Selected parts that sit in a stack, in position order."""
        chosen = [p for p in self.parts if p.stack is not None and (stack is None or p.stack == stack)]
        return sorted(chosen, key=lambda p: (p.stack, p.position if p.position is not None else 10**6))

    def stacks(self) -> list[str]:
        return sorted({p.stack for p in self.parts if p.stack is not None})


class StackBoard(Model):
    part: str = Field(description="Catalogue part id.")
    options: dict[str, str] = Field(default_factory=dict, description="Chosen option-sheet choices.")


class StackList(Model):
    """A bare list of boards for the conflict checker."""

    schema_: Literal["gencube.stack/1"] = Field(STACK_SCHEMA, alias="schema", description="Schema name and version.")
    profile: str = Field(description="Backbone profile id.")
    description: LocalText | None = Field(None, description="What the stack is.")
    boards: list[StackBoard] = Field(description="Boards in stack order.")

    model_config = {**Model.model_config, "populate_by_name": True}
