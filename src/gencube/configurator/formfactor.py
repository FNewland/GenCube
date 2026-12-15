"""Form-factor tables (schema ``gencube.form_factor/1``, files in ``data/form_factors/``).

One file per spacecraft size: the limits of the CubeSat Design Specification Rev 14.1 and,
per dispenser, the limits that dispenser sets. Every value carries its source and confidence.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import Field

from ..core.errors import DataError
from ..core.io import read_yaml, validate_model
from ..core.values import LocalText, Model, Provenance, Value
from ..core.vocab import SizeClass

FORM_FACTOR_SCHEMA = "gencube.form_factor/1"


class CdsLimits(Model):
    """Limits of the CubeSat Design Specification for one size."""

    rail_length_mm: Value | None = Field(None, description="Rail length along Z.")
    cross_section_mm: Value | None = Field(None, description="Cross-section [X, Y].")
    mass_max_kg: Value | None = Field(None, description="Largest mass.")
    cog_limit_mm: Value | None = Field(None, description="Largest offset of the centre of gravity from the geometric centre, [X, Y, Z].")
    protrusion_max_mm: Value | None = Field(None, description="Largest protrusion normal to the rail plane.")
    rail_width_min_mm: Value | None = Field(None, description="Smallest rail width.")
    rail_end_contact_mm: Value | None = Field(None, description="Smallest contact area on each rail end, [a, b].")
    rail_contact_fraction_min: Value | None = Field(None, description="Smallest fraction of the rail in contact with the dispenser.")
    rf_silence_min: Value | None = Field(None, description="Minutes without any RF emission after deployment.")
    deployables_wait_min: Value | None = Field(None, description="Minutes before a deployable may be released.")
    deployment_switches_min: Value | None = Field(None, description="Smallest number of deployment switches.")
    rbf_pin: LocalText | None = Field(None, description="Remove-before-flight pin rule.")
    rf_inhibits_min: Value | None = Field(None, description="Independent inhibits on RF transmission.")
    deployable_inhibits_min: Value | None = Field(None, description="Independent inhibits on deployables.")
    propulsion_inhibits_min: Value | None = Field(None, description="Inhibits to activation of a propulsion system.")
    power_state: LocalText | None = Field(None, description="Power state before deployment.")


class DispenserVariant(Model):
    """What one dispenser sets for this size."""

    name: LocalText = Field(description="Name shown to users.")
    provider: str = Field(description="Dispenser maker or operator.")
    retention: Literal["rail", "tab"] = Field(description="rail: held by four rails. tab: clamped by two tabs.")
    launch: Literal["free_flyer", "iss"] = Field(description="free_flyer: rideshare launch. iss: deployed from the space station.")
    designation: str | None = Field(None, description="What the provider calls this slot (6U XL, W6U).")
    rail_length_mm: Value | None = Field(None, description="Rail or tab length; a [min, max] pair where the document gives a range.")
    mass_max_kg: Value | None = Field(None, description="Largest mass.")
    mass_min_kg: Value | None = Field(None, description="Smallest mass.")
    cog_limit_mm: Value | None = Field(None, description="Largest centre-of-gravity offset [X, Y, Z].")
    protrusion_max_mm: Value | None = Field(None, description="Largest lateral protrusion.")
    ballistic_number_max_kg_m2: Value | None = Field(None, description="Largest ballistic number.")
    rf_silence_min: Value | None = Field(None, description="Minutes without RF emission after ejection.")
    deployables_wait_min: Value | None = Field(None, description="Minutes before a deployable may be released.")
    deployment_switches_min: Value | None = Field(None, description="Smallest number of deployment switches.")
    switches_and_inhibits: LocalText | None = Field(None, description="Switch and inhibit rules in words.")
    notes: list[LocalText] = Field(default_factory=list, description="Remarks, naming conventions included.")


class FormFactor(Model):
    schema_: Literal["gencube.form_factor/1"] = Field(FORM_FACTOR_SCHEMA, alias="schema", description="Schema name and version.")
    id: str = Field(description="File id: the size in lower case.")
    size: SizeClass = Field(description="Spacecraft size.")
    custom: bool = Field(False, description="True for a custom size (4U).")
    note: LocalText | None = Field(None, description="Remark on the size.")
    provenance: Provenance = Field(default_factory=Provenance, description="Default provenance.")
    cds: CdsLimits = Field(default_factory=CdsLimits, description="CubeSat Design Specification Rev 14.1 limits.")
    dispensers: dict[str, DispenserVariant] = Field(default_factory=dict, description="Dispenser variants by key.")
    notes: list[LocalText] = Field(default_factory=list, description="Remarks.")

    model_config = {**Model.model_config, "populate_by_name": True}


def form_factor_path(root: str | Path, size: str) -> Path:
    return Path(root) / "data" / "form_factors" / f"{str(size).lower()}.yaml"


def load_form_factor(root: str | Path, size: str) -> FormFactor:
    """Load and validate the table of one size from ``data/form_factors/``."""
    path = form_factor_path(root, size)
    if not path.is_file():
        raise DataError("error.file_not_found", path=str(path))
    return validate_model(FormFactor, read_yaml(path), str(path))


def number(value: Value | None):
    """The plain value of a Value, or None when it is absent or unknown."""
    return None if value is None else value.value


def export_schema(folder: str | Path) -> Path:
    """Write the JSON Schema of the form-factor table into ``folder``."""
    import json

    path = Path(folder) / "gencube.form_factor.1.schema.json"
    schema = FormFactor.model_json_schema(by_alias=True)
    schema["$id"] = FORM_FACTOR_SCHEMA
    path.write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path
