"""Regulatory inputs of one mission (``gencube.regulatory_inputs/1``).

The core ``MissionProject`` holds the baseline (orbit family, radio plan, ground stations,
launch). The filings need more: orbital elements, radio parameters per link, the debris
analysis results, the sensor, the launch details and the state of each filing. Until the
core carries them, they live in this companion file, keyed to the mission id. Lifetime,
reliability and collision figures are results of the design analysis and are accepted
here as inputs with the tool that produced them.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from gencube.core import read_yaml
from gencube.core.errors import DataError

INPUTS_SCHEMA = "gencube.regulatory_inputs/1"
LocalText = str | dict[str, str]
PurposeCategory = Literal["amateur", "educational", "research", "technology_demonstration", "earth_observation", "commercial", "operational"]


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class Purpose(_Model):
    categories: list[PurposeCategory] = Field(default_factory=list, description="What the mission is for.")
    amateur_component: LocalText | None = Field(None, description="The amateur component, when there is one.")
    amateur_licensee_responsible: bool | None = Field(None, description="A licensed radio amateur is responsible for the satellite's communications.")
    pecuniary_interest: bool | None = Field(None, description="True when the mission has a financial interest.")
    revenue: bool | None = Field(None, description="True when the mission earns revenue.")
    time_limited: bool | None = Field(None, description="True for a time-limited experiment or demonstration.")
    signals_unencrypted: bool | None = Field(None, description="Signals are unencrypted except telecommand.")
    formats_published_url: str | None = Field(None, description="Where modulation and telemetry formats are published.")
    administration_direction: bool | None = Field(None, description="The administration has directed in writing that the satellite use an amateur band under a non-amateur licence.")
    payload_data_use: Literal["amateur_outreach", "research", "commercial", "none"] | None = Field(None, description="What the payload data are used for.")


class Satellites(_Model):
    count: int | None = Field(None, description="Number of satellites.")
    itu_name: str | None = Field(None, description="Name to register at the ITU; the mission short name when absent.")


class Schedule(_Model):
    entry_into_service: str | None = Field(None, description="Entry-into-service date.")
    earth_station_start: str | None = None
    earth_station_term: str | None = None


class OrbitDetail(_Model):
    apogee_km: float | None = None
    perigee_km: float | None = None
    inclination_deg: float | None = None
    raan_deg: float | None = None
    argument_of_perigee_deg: float | None = None
    initial_phase_deg: float | None = None
    planes: int | None = None
    satellites_per_plane: int | None = None
    tolerances: str | None = None
    repeat_cycle: str | None = None


class Platform(_Model):
    description: LocalText | None = Field(None, description="Functional description of the spacecraft.")
    mass_kg: float | None = None
    area_to_mass_m2_per_kg: float | None = None
    smallest_dimension_cm: float | None = Field(None, description="Overrides the value taken from the size class.")
    propulsion: bool | None = None
    propulsion_description: LocalText | None = None
    transmitter_shutoff: LocalText | None = Field(None, description="How the transmitter is shut off on command.")
    command_cipher: LocalText | None = Field(None, description="Plain description of the telecommand cipher. No keys, no implementation detail.")
    attitude_control: LocalText | None = None
    data_handling: LocalText | None = None
    hazardous_materials: LocalText | None = None
    drawing_reference: str | None = None
    service_area: LocalText | None = None
    capacity_statement: LocalText | None = None
    coverage_statement: LocalText | None = None


class LinkDetail(_Model):
    modulation: str | None = Field(None, description="Modulation name known to the emission calculator (GMSK, 2FSK, BPSK, QPSK...).")
    data_rate_bps: float | None = None
    deviation_hz: float | None = Field(None, description="Peak frequency deviation for FSK.")
    coding_rate: float | None = Field(None, description="Code rate of the channel coding, 0 to 1.")
    information: Literal["data", "telemetry", "telecommand", "mixed"] | None = None
    emission_designator: str | None = Field(None, description="Overrides the computed designator.")
    tx_power_w: float | None = None
    eirp_dbw: float | None = None
    antenna_gain_dbi: float | None = None
    antenna_pattern: str | None = None
    polarisation: str | None = None
    noise_temperature_k: float | None = None
    power_density_dbw_hz: float | None = None
    tuning_range: str | None = None
    beam: str | None = None
    class_of_station: str | None = None
    nature_of_service: str | None = None
    api_range_mhz: list[float] | None = Field(None, description="Frequency range to file in the API, [low, high].")


class Tool(_Model):
    name: str
    version: str | None = None


class Debris(_Model):
    orbital_lifetime_years: float | None = Field(None, description="Orbital lifetime from deployment, from the design analysis.")
    post_mission_lifetime_years: float | None = Field(None, description="Time in orbit after the end of operational life.")
    disposal_method: LocalText | None = None
    disposal_reliability: float | None = Field(None, description="Probability of successful disposal, 0 to 1.")
    disposal_orbit: str | None = None
    mitigation_strategy: LocalText | None = None
    operational_debris: LocalText | None = None
    collision_probability_large: float | None = None
    collision_probability_small: float | None = None
    objects_within_30km: LocalText | None = None
    tool: Tool | None = None
    avoidance_method: LocalText | None = None
    avoidance_capability: LocalText | None = None
    above_crewed_altitudes: bool | None = None
    alternative_measures: LocalText | None = None
    casualty_probability: float | None = None
    surviving_debris: LocalText | None = None
    report_reference: str | None = None


class PayloadSensor(_Model):
    type: Literal["optical_passive", "radio_passive", "active", "none"] | None = None
    modes: str | None = None
    resolution_m: float | None = None
    spectral_bands: str | None = None
    field_of_view_deg: float | None = None
    geolocation_accuracy: str | None = None
    active_characteristics: LocalText | None = None
    passive_characteristics: LocalText | None = None


class LaunchDetail(_Model):
    vehicle: str | None = None
    site: str | None = None
    launching_states: str | None = None
    international_designator: str | None = None


class Itu(_Model):
    sdm: bool | None = Field(None, description="True to prepare the Resolution 32 short-duration variant.")
    intersatellite_network: str | None = None


class FilingState(_Model):
    status: Literal["not_started", "drafted", "submitted", "published", "granted", "refused"] | None = None
    reference: str | None = None
    date: str | None = None


class DataPolicy(_Model):
    communication_plan: LocalText | None = None
    minimum_delivery_time: str | None = None
    system_participants: list[str] = Field(default_factory=list)


class Analysis(_Model):
    link_budget_reference: str | None = None
    power_budget_reference: str | None = None


class ExportInputs(_Model):
    destination_country: str | None = None
    consignee: str | None = None
    end_use: LocalText | None = None
    shipping_date: str | None = None


class RegulatoryInputs(_Model):
    schema_: Literal["gencube.regulatory_inputs/1"] = Field(INPUTS_SCHEMA, alias="schema")
    mission: str | None = Field(None, description="Id of the mission these inputs belong to.")
    purpose: Purpose = Field(default_factory=Purpose)
    satellites: Satellites = Field(default_factory=Satellites)
    schedule: Schedule = Field(default_factory=Schedule)
    orbit: OrbitDetail = Field(default_factory=OrbitDetail)
    platform: Platform = Field(default_factory=Platform)
    links: dict[str, LinkDetail] = Field(default_factory=dict, description="Radio parameters by link id of the mission's radio_plan.")
    debris: Debris = Field(default_factory=Debris)
    payload_sensor: PayloadSensor = Field(default_factory=PayloadSensor)
    launch: LaunchDetail = Field(default_factory=LaunchDetail)
    itu: Itu = Field(default_factory=Itu)
    filings: dict[str, FilingState] = Field(default_factory=dict, description="State of each filing, keyed by filing id with hyphens written as underscores.")
    data_policy: DataPolicy = Field(default_factory=DataPolicy)
    analysis: Analysis = Field(default_factory=Analysis)
    export: ExportInputs = Field(default_factory=ExportInputs)
    notes: list[str] = Field(default_factory=list)


def load_inputs(path: str | Path | None) -> RegulatoryInputs:
    if path is None:
        return RegulatoryInputs()
    raw = read_yaml(path)
    if not isinstance(raw, dict) or raw.get("schema") != INPUTS_SCHEMA:
        raise DataError("error.wrong_schema", path=str(path), schema=str((raw or {}).get("schema")), expected=INPUTS_SCHEMA)
    try:
        return RegulatoryInputs.model_validate(raw)
    except Exception as exc:
        raise DataError("error.validation", path=str(path), detail=str(exc).replace("\n", " ")) from exc
