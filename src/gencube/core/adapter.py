"""AdapterBuild (schema ``gencube.adapter/1``): how one blank is built for one catalogue board."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from .part import ID_PATTERN
from .values import LocalText, Model, Provenance
from .vocab import AdapterBlank, PortClass, SignalFunction, VerificationStatus

ADAPTER_SCHEMA = "gencube.adapter/1"


class PinMap(Model):
    function: SignalFunction = Field(description="Backbone function being carried.")
    backbone_pin: str = Field(description="Pin on the backbone side.")
    board_pin: str = Field(description="Pin on the catalogue board side.")
    link: str | None = Field(None, description="Id of the solder link or jumper that makes the connection.")


class HarnessBreakout(Model):
    port_class: PortClass = Field(description="Port class of the breakout.")
    connector: str | None = Field(None, description="Connector on the adapter.")
    board_pins: list[str] = Field(default_factory=list, description="Board pins brought out.")
    note: str | None = Field(None, description="Remark.")


class Verification(Model):
    status: VerificationStatus = Field(VerificationStatus.not_started, description="How far the build has been verified.")
    note: str | None = Field(None, description="Evidence or remark.")


class AdapterBuild(Model):
    schema_: Literal["gencube.adapter/1"] = Field(ADAPTER_SCHEMA, alias="schema", description="Schema name and version.")
    id: str = Field(pattern=ID_PATTERN, description="Id of the build file.")
    blank: AdapterBlank = Field(description="Which blank design: load_board, power_system, computer, or none.")
    target_part: str = Field(description="Id of the catalogue part the adapter is built for.")
    target_options: dict[str, str] = Field(default_factory=dict, description="Option choices of the target part the build assumes.")
    profile: str = Field(description="Backbone profile id.")
    provenance: Provenance = Field(default_factory=Provenance, description="Default provenance.")
    mapping: list[PinMap] = Field(default_factory=list, description="Connections made, backbone function to board pin.")
    blocked_pins: list[str] = Field(default_factory=list, description="Board pins left open. An adapter carries no inhibit function; inhibit lines go by harness.")
    harness_breakouts: list[HarnessBreakout] = Field(default_factory=list, description="Board pins brought out to harness connectors, by port class.")
    checks_required: list[LocalText] = Field(default_factory=list, description="Checks to do before the adapter is used.")
    verification: Verification = Field(default_factory=Verification, description="Verification status.")

    model_config = {**Model.model_config, "populate_by_name": True}
