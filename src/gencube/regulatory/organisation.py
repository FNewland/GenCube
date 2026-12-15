"""Organisation profile (``gencube.organisation/1``).

The profile holds what belongs to the organisation and changes rarely: legal identity,
contacts, the licensee, the control centre, earth station sites and, where relevant, the
amateur licensee. It is stored outside the mission file, in the private store
(``<private>/organisations/<id>.yaml``), so that several missions reuse it and no
personal data enters the repository. The example in ``examples/regulatory`` uses invented
people.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from gencube.core import find_repo_root, read_yaml
from gencube.core.errors import DataError
from gencube.core.store import is_inside, private_root_default

ORGANISATION_SCHEMA = "gencube.organisation/1"
LocalText = str | dict[str, str]
Attested = Literal["yes", "no", "not_applicable", "pending"] | None


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class Contact(_Model):
    name: str | None = Field(None, description="Name of the person or desk.")
    role: str | None = Field(None, description="Role or title.")
    email: str | None = Field(None, description="Email address.")
    phone: str | None = Field(None, description="Telephone number.")
    address: str | None = Field(None, description="Postal address when it differs from the organisation's.")


class Contacts(_Model):
    primary: Contact = Field(default_factory=Contact, description="General contact.")
    regulatory: Contact = Field(default_factory=Contact, description="Contact named on ISED and ITU filings.")
    operations_24_7: Contact = Field(default_factory=Contact, description="Contact reachable at all times for conjunction alerts.")
    rsssa: Contact = Field(default_factory=Contact, description="Contact person proposed in the remote sensing application.")
    signing_officer: Contact = Field(default_factory=Contact, description="Officer who signs affidavits and letters.")
    export: Contact = Field(default_factory=Contact, description="Export-control contact.")


class Incorporation(_Model):
    name: str | None = Field(None, description="Name of incorporation.")
    date: str | None = Field(None, description="Date of incorporation, YYYY-MM-DD.")
    jurisdiction: str | None = Field(None, description="Jurisdiction of incorporation.")
    number: str | None = Field(None, description="Incorporation or registration number.")


class Licensee(_Model):
    name: str | None = Field(None, description="Entity that holds the licences.")
    ised_account: str | None = Field(None, description="Account in ISED's Spectrum Management System.")
    itu_operating_agency: str | None = Field(None, description="ITU operating agency code, when one exists.")
    itu_esubmission_id: str | None = Field(None, description="ITU e-Submission user ID obtained through ISED.")


class ControlCentre(_Model):
    name: str | None = Field(None, description="Name of the control centre.")
    address: str | None = Field(None, description="Address.")
    municipality: str | None = None
    province: str | None = None
    country: str | None = Field(None, description="Country; ISED expects the network operations centre in Canada.")
    latitude_deg: float | None = None
    longitude_deg: float | None = None
    canadian_staff_statement: LocalText | None = Field(None, description="Statement that Canadian staff can command the satellite.")
    third_party: bool | None = Field(None, description="True when a third party runs the facility.")
    third_party_agreement: str | None = Field(None, description="Reference of the letter and contract for a third-party facility.")


class Antenna(_Model):
    centre_height_m: float | None = None
    diameter_m: float | None = None
    tx_gain_dbi: float | None = None
    rx_gain_dbi: float | None = None
    beamwidth_deg: float | None = None
    pattern: str | None = Field(None, description="ITU reference pattern or the name of a measured diagram.")
    azimuth_range_deg: list[float] | None = None
    elevation_range_deg: list[float] | None = None


class StationRadio(_Model):
    tx_power_w: float | None = None
    power_density_dbw_hz: float | None = None
    noise_temperature_k: float | None = None
    c_n_db: float | None = None


class Attestations(_Model):
    srsp_101: Attested = None
    srsp_102: Attested = None
    safety_code_6: Attested = None
    cpc_2_0_03_land_use: Attested = None
    engineer_certification: Attested = None
    emc_study: Attested = None
    impact_assessment: Attested = None
    transport_canada_nav_canada: Attested = None


class EarthStation(_Model):
    name: str = Field(description="Station name; matches the name in the mission file's ground_stations.")
    operator: str | None = None
    country: str | None = Field(None, description="Country of the site.")
    municipality: str | None = None
    address: str | None = Field(None, description="Address or site name.")
    latitude_deg: float | None = Field(None, description="WGS84 latitude.")
    longitude_deg: float | None = Field(None, description="WGS84 longitude.")
    ground_elevation_m: float | None = None
    transportable: bool | None = None
    operating_radius_km: float | None = None
    itu_class_of_station: str | None = None
    nature_of_service: str | None = None
    call_sign: str | None = None
    licence_reference: str | None = Field(None, description="Licence held for the site, when one exists.")
    antenna: Antenna = Field(default_factory=Antenna)
    radio: StationRadio = Field(default_factory=StationRadio)
    attestations: Attestations = Field(default_factory=Attestations)


class Amateur(_Model):
    licensee_name: str | None = Field(None, description="Licensed radio amateur responsible for the satellite's transmitter.")
    call_sign: str | None = None
    email: str | None = None
    certificate_qualification: str | None = Field(None, description="Operator certificate qualification; the level ISED requires is not confirmed.")
    national_society: str | None = Field(None, description="National amateur radio society consulted.")
    amsat_organisation: str | None = Field(None, description="AMSAT organisation consulted.")


class Ownership(_Model):
    directors: list[str] = Field(default_factory=list, description="Chief executive officer and directors.")
    operations_officers: list[str] = Field(default_factory=list)
    owners_10_percent: list[str] = Field(default_factory=list, description="Owners of 10% or more, and controlling persons.")
    secured_creditors: list[str] = Field(default_factory=list)
    creditors_over_5_percent: list[str] = Field(default_factory=list)
    affiliated_entities: list[str] = Field(default_factory=list)


class Ssa(_Model):
    provider: str | None = Field(None, description="Space situational awareness service the operator registers with.")
    registration_reference: str | None = None


class Security(_Model):
    command_protection_plan_reference: str | None = Field(None, description="Reference of the command protection plan; the plan itself stays out of GenCube.")
    data_protection_plan_reference: str | None = None
    combined_plan: bool | None = None


class Export(_Model):
    controlled_goods_registration: str | None = Field(None, description="Controlled Goods Program registration, when one exists.")


class Organisation(_Model):
    schema_: Literal["gencube.organisation/1"] = Field(ORGANISATION_SCHEMA, alias="schema")
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9.\-]*$", description="Id named by the mission file's organisation key.")
    synthetic: bool = Field(False, description="True for an example with invented people and values.")
    legal_name: str = Field(description="Legal name of the organisation.")
    short_name: str | None = None
    type: Literal["university", "college", "company", "government", "club", "other"] | None = None
    address: str | None = None
    records_address: str | None = Field(None, description="Address where records are kept.")
    eligibility_statement: LocalText | None = Field(None, description="Statement of eligibility under section 9 of the Radiocommunication Regulations.")
    incorporation: Incorporation = Field(default_factory=Incorporation)
    contacts: Contacts = Field(default_factory=Contacts)
    licensee: Licensee = Field(default_factory=Licensee)
    control_centre: ControlCentre = Field(default_factory=ControlCentre)
    earth_stations: dict[str, EarthStation] = Field(default_factory=dict, description="Earth station sites by id.")
    amateur: Amateur = Field(default_factory=Amateur)
    ownership: Ownership = Field(default_factory=Ownership)
    ssa: Ssa = Field(default_factory=Ssa)
    conjunction_procedures: LocalText | None = Field(None, description="Conjunction procedures and action thresholds.")
    security: Security = Field(default_factory=Security)
    export: Export = Field(default_factory=Export)
    notes: list[str] = Field(default_factory=list)


def organisations_dir(private: str | Path | None = None) -> Path:
    return (Path(private).expanduser() if private else private_root_default()) / "organisations"


def load_organisation_file(path: str | Path) -> Organisation:
    raw = read_yaml(path)
    if not isinstance(raw, dict) or raw.get("schema") != ORGANISATION_SCHEMA:
        raise DataError("error.wrong_schema", path=str(path), schema=str((raw or {}).get("schema")), expected=ORGANISATION_SCHEMA)
    try:
        return Organisation.model_validate(raw)
    except Exception as exc:  # pydantic.ValidationError
        raise DataError("error.validation", path=str(path), detail=str(exc).replace("\n", " ")) from exc


def find_organisation(org_id: str | None, private: str | Path | None = None, explicit: str | Path | None = None) -> Organisation | None:
    """Load the profile named by a mission: an explicit file wins, then the private store. None when absent."""
    if explicit:
        return load_organisation_file(explicit)
    if not org_id:
        return None
    path = organisations_dir(private) / f"{org_id.lower()}.yaml"
    return load_organisation_file(path) if path.is_file() else None


def in_repository(path: str | Path, root: str | Path | None = None) -> bool:
    """True when ``path`` lies inside the repository, where real personal data must not go."""
    try:
        repo = Path(root) if root else find_repo_root()
    except DataError:
        return False
    return is_inside(Path(path), repo)
