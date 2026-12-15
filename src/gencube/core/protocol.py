"""UnitProtocol (schema ``gencube.protocol/1``): a unit's command and telemetry protocol as data.

Commands and telemetry are mappings keyed by name so that a private overlay can
add one entry. A protocol file is tiered public or private like a part record.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from .part import ID_PATTERN, Completeness, GroupStatus
from .values import LocalText, Model, Provenance, Value
from .vocab import BusType, Category, Framing, ProtocolFamily, TransactionPattern

PROTOCOL_SCHEMA = "gencube.protocol/1"


class Transport(Model):
    bus: BusType = Field(description="Bus the protocol runs on.")
    address: Value | None = Field(None, description="I2C address, CAN id or CSP node.")
    port: Value | None = Field(None, description="CSP port.")
    speed: Value | None = Field(None, description="Bit rate.")
    settings: str | None = Field(None, description="UART settings.")
    option: str | None = Field(None, description="Option-sheet choice of the part that selects this transport, as name=choice.")


class FramingSpec(Model):
    style: Framing = Field(Framing.none, description="Framing from the closed list; custom names a hand-written hook.")
    checksum: str | None = Field(None, description="Checksum rule.")
    endian: Literal["little", "big"] | None = Field(None, description="Byte order of multi-byte fields.")
    params: dict[str, Any] = Field(default_factory=dict, description="Parameters of the framing.")
    hook: str | None = Field(None, description="Name of the hand-written hook when style is custom.")


class Timing(Model):
    min_gap_ms: float | None = Field(None, description="Shortest time between commands.")
    reply_delay_ms: float | None = Field(None, description="Wait between write and read.")
    timeout_ms: float | None = Field(None, description="Reply timeout.")
    retries: int | None = Field(None, description="Retries before the unit is reported silent.")
    watchdog_command: str | None = Field(None, description="Command that services the unit's watchdog.")
    watchdog_period_s: float | None = Field(None, description="Longest time between watchdog services.")


class Conversion(Model):
    kind: Literal["none", "linear", "polynomial", "lookup", "vendor_curve"] = Field("none", description="Kind of raw-to-engineering conversion.")
    coefficients: list[float] = Field(default_factory=list, description="Coefficients, lowest order first.")
    table: dict[str, float | str] = Field(default_factory=dict, description="Lookup table.")
    curve: str | None = Field(None, description="Name of a vendor curve with per-unit constants.")


class DataField(Provenance):
    name: str = Field(description="Field name.")
    type: str | None = Field(None, description="u8, i16, u32, f32, bytes, string, bitfield...")
    offset: int | None = Field(None, description="Byte offset in the reply or argument block.")
    bits: list[int] | None = Field(None, description="[first, last] bit for a bit field.")
    unit: str | None = Field(None, description="Engineering unit after conversion.")
    convert: Conversion | None = Field(None, description="Raw-to-engineering conversion.")
    class_field: str | None = Field(None, description="Field of the generic class interface this maps to.")
    description: LocalText | None = Field(None, description="Meaning of the field.")


class Command(Provenance):
    code: list[int] | str | None = Field(None, description="Command bytes, or the text template for an ASCII protocol.")
    args: list[DataField] = Field(default_factory=list, description="Arguments in order.")
    reply: list[DataField] = Field(default_factory=list, description="Reply fields in order.")
    reply_len: int | None = Field(None, description="Reply length in bytes.")
    pattern: TransactionPattern | None = Field(None, description="Transaction pattern of this command.")
    class_op: str | None = Field(None, description="Operation of the generic class interface this maps to.")
    description: LocalText | None = Field(None, description="What the command does.")


class TelemetryItem(Provenance):
    request: list[int] | str | None = Field(None, description="Request bytes or text.")
    reply_len: int | None = Field(None, description="Reply length in bytes.")
    fields: list[DataField] = Field(default_factory=list, description="Fields of the reply.")
    pattern: TransactionPattern | None = Field(None, description="Transaction pattern.")
    period_s: float | None = Field(None, description="Suggested polling period.")
    description: LocalText | None = Field(None, description="What the item reports.")


class PatternUse(Model):
    use: TransactionPattern = Field(description="Pattern from the closed list.")
    roles: dict[str, str] = Field(default_factory=dict, description="Command or telemetry name playing each role of the pattern (arm, act, verify...).")
    hook: str | None = Field(None, description="Hand-written hook when use is custom.")


class UnitProtocol(Model):
    schema_: Literal["gencube.protocol/1"] = Field(PROTOCOL_SCHEMA, alias="schema", description="Schema name and version.")
    id: str = Field(pattern=ID_PATTERN, description="Id of the protocol description.")
    unit_class: Category = Field(description="Generic unit class the protocol is mapped to.")
    family: ProtocolFamily = Field(ProtocolFamily.unknown, description="Protocol family.")
    summary: LocalText | None = Field(None, description="One line on the protocol.")
    provenance: Provenance = Field(default_factory=Provenance, description="Default source, confidence and tier.")
    transports: dict[str, Transport] = Field(default_factory=dict, description="Alternative transports by name.")
    framing: FramingSpec = Field(default_factory=FramingSpec, description="Framing and checksum.")
    timing: Timing = Field(default_factory=Timing, description="Timing constraints.")
    commands: dict[str, Command] = Field(default_factory=dict, description="Commands by name.")
    telemetry: dict[str, TelemetryItem] = Field(default_factory=dict, description="Telemetry items by name.")
    patterns: list[PatternUse] = Field(default_factory=list, description="Multi-step transactions.")
    class_interface: dict[str, str] = Field(default_factory=dict, description="Generic class operation to command name, for operations not mapped on a command.")
    status: GroupStatus = Field(default_factory=lambda: GroupStatus(status="missing"), description="Completeness of the description and what to upload.")
    notes: list[str] = Field(default_factory=list, description="Remarks.")

    model_config = {**Model.model_config, "populate_by_name": True}
