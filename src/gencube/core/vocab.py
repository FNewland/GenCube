"""Controlled vocabularies of the GenCube core.

Every list here is closed. A file that uses a word outside a list fails
validation. Add a word here (and to the documentation) before using it in data.
"""

from __future__ import annotations

from enum import Enum


class StrEnum(str, Enum):
    def __str__(self) -> str:  # so f-strings and YAML dumps show the bare word
        return self.value


class Confidence(StrEnum):
    """How far a recorded value can be trusted."""

    confirmed = "confirmed"      # read in the source document by a person, or checked against it
    extracted = "extracted"      # read by text extraction, not yet checked against the document
    second_hand = "second_hand"  # reported by a source other than the maker
    derived = "derived"          # computed from other recorded values
    assumed = "assumed"          # a working assumption, stated as such
    unknown = "unknown"          # no information


class Tier(StrEnum):
    """Where a value may be stored."""

    public = "public"    # may sit in the repository
    private = "private"  # private store only


class Category(StrEnum):
    structure = "structure"
    eps = "eps"
    battery = "battery"
    solar_panel = "solar_panel"
    obc = "obc"
    uhf_radio = "uhf_radio"
    sband_tx = "sband_tx"
    xband_tx = "xband_tx"
    antenna = "antenna"
    antenna_release = "antenna_release"
    adcs_integrated = "adcs_integrated"
    reaction_wheel = "reaction_wheel"
    magnetorquer = "magnetorquer"
    sun_sensor = "sun_sensor"
    star_tracker = "star_tracker"
    magnetometer = "magnetometer"
    gnss = "gnss"
    propulsion = "propulsion"
    camera = "camera"
    payload_processor = "payload_processor"
    deployable = "deployable"
    harness_adapter = "harness_adapter"
    adapter_board = "adapter_board"
    mechanical_adapter = "mechanical_adapter"
    carrier_board = "carrier_board"            # dock or carrier: a stack board that hosts daughter modules
    reference_backbone = "reference_backbone"  # a published bus or backplane definition, recorded for comparison
    custom = "custom"


class SignalFunction(StrEnum):
    """What a pin does, in GenCube's own words. The vendor's name is kept beside it."""

    I2C_A_SDA = "I2C_A_SDA"
    I2C_A_SCL = "I2C_A_SCL"
    I2C_B_SDA = "I2C_B_SDA"
    I2C_B_SCL = "I2C_B_SCL"
    CAN_A_L = "CAN_A_L"
    CAN_A_H = "CAN_A_H"
    CAN_B_L = "CAN_B_L"
    CAN_B_H = "CAN_B_H"
    CAN_A_UNSPEC = "CAN_A_UNSPEC"  # a CAN line whose polarity (high or low) the source does not state
    P5V = "P5V"            # permanent 5 V rail
    P3V3 = "P3V3"          # permanent 3.3 V rail
    VBAT = "VBAT"          # battery bus
    P_OTHER = "P_OTHER"    # any other supply pin (charge input, backup rail, unit supply)
    SW_OUT = "SW_OUT"      # switched power output
    SW_EN = "SW_EN"        # enable line of a switched output
    GND = "GND"
    AGND = "AGND"          # analogue ground
    CHASSIS = "CHASSIS"    # structure or shield
    UART_TX = "UART_TX"
    UART_RX = "UART_RX"
    RS4XX = "RS4XX"        # RS-422 or RS-485 differential line
    SPI_SCK = "SPI_SCK"
    SPI_MOSI = "SPI_MOSI"
    SPI_MISO = "SPI_MISO"
    SPI_CS = "SPI_CS"
    GPIO = "GPIO"
    PPS = "PPS"
    RESET = "RESET"
    SHUTDOWN = "SHUTDOWN"
    INH_RBF = "INH_RBF"    # remove-before-flight switch terminal
    INH_SEP = "INH_SEP"    # separation (deployment) switch terminal
    INH_KILL = "INH_KILL"  # kill switch terminal where the vendor does not say which kind
    RF = "RF"
    ANALOG = "ANALOG"
    DEBUG = "DEBUG"        # JTAG, SWD, console
    HS_DATA = "HS_DATA"    # LVDS, SpaceWire, Ethernet, USB
    RESERVED = "RESERVED"  # reserved or user-defined by the vendor
    NC = "NC"              # stated as not connected
    OTHER = "OTHER"


POWER_FUNCTIONS = frozenset(
    {SignalFunction.P5V, SignalFunction.P3V3, SignalFunction.VBAT, SignalFunction.P_OTHER, SignalFunction.SW_OUT}
)
GROUND_FUNCTIONS = frozenset({SignalFunction.GND, SignalFunction.AGND, SignalFunction.CHASSIS})
UNCONNECTED_FUNCTIONS = frozenset({SignalFunction.NC})

#: Functions that differ only by bus instance belong to one class (I2C_A_SDA and I2C_B_SDA).
FUNCTION_CLASS = {
    SignalFunction.I2C_A_SDA: "I2C_SDA",
    SignalFunction.I2C_B_SDA: "I2C_SDA",
    SignalFunction.I2C_A_SCL: "I2C_SCL",
    SignalFunction.I2C_B_SCL: "I2C_SCL",
    SignalFunction.CAN_A_L: "CAN_L",
    SignalFunction.CAN_B_L: "CAN_L",
    SignalFunction.CAN_A_H: "CAN_H",
    SignalFunction.CAN_B_H: "CAN_H",
    SignalFunction.GND: "GND",
    SignalFunction.AGND: "GND",
}


#: Functions the source leaves half-stated, with the function classes each may turn out to be.
#: The stack check asks for confirmation where one of these meets a function of a listed class.
UNSPECIFIED_FUNCTIONS = {SignalFunction.CAN_A_UNSPEC: frozenset({"CAN_L", "CAN_H", "CAN_A_UNSPEC"})}


def may_be(function: SignalFunction, other: SignalFunction) -> bool:
    """True when ``function`` is half-stated by its source and may be the same signal as ``other``."""
    return function in UNSPECIFIED_FUNCTIONS and FUNCTION_CLASS.get(other, other.value) in UNSPECIFIED_FUNCTIONS[function]


def function_kind(function: SignalFunction) -> str:
    """Return ``power``, ``ground``, ``none`` or ``signal`` for a signal function."""
    if function in POWER_FUNCTIONS:
        return "power"
    if function in GROUND_FUNCTIONS:
        return "ground"
    if function in UNCONNECTED_FUNCTIONS:
        return "none"
    return "signal"


def function_class(function: SignalFunction) -> str:
    return FUNCTION_CLASS.get(function, function.value)


class Direction(StrEnum):
    """Seen from the board. For a power pin ``out`` means the board feeds the rail."""

    in_ = "in"
    out = "out"
    bidir = "bidir"
    passive = "passive"
    unknown = "unknown"


class Fitting(StrEnum):
    fixed = "fixed"        # always connected
    optional = "optional"  # connected only when ordered or when a link is fitted
    unknown = "unknown"


class PortClass(StrEnum):
    """The ten peripheral port classes. Names and definitions are in data/port_classes.yaml."""

    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"
    P5 = "P5"
    P6 = "P6"
    P7 = "P7"
    P8 = "P8"
    P9 = "P9"
    P10 = "P10"


class ThermalClass(StrEnum):
    T0 = "T0"  # stack conduction and radiation only
    T1 = "T1"  # one bracket or strap to a side panel
    T2 = "T2"  # bolted to a radiating face
    T3 = "T3"  # battery with heater
    T4 = "T4"  # anything else; full analysis
    unknown = "unknown"


class GroundingClass(StrEnum):
    rc_tied = "rc_tied"      # holes or case tied to 0 V through capacitors and a high resistance
    isolated = "isolated"    # holes or case not connected to 0 V
    hard_tied = "hard_tied"  # holes tied to 0 V by a direct link
    rf = "rf"                # coax shield is case and 0 V
    unknown = "unknown"


class ExportStatus(StrEnum):
    none_known = "none_known"
    permit_required = "permit_required"
    controlled = "controlled"
    unknown = "unknown"


class DataGroup(StrEnum):
    pins = "pins"
    electrical_limits = "electrical_limits"
    grounding = "grounding"
    command_set = "command_set"
    mechanical_drawing = "mechanical_drawing"
    thermal_limits = "thermal_limits"
    inhibits = "inhibits"


class GroupState(StrEnum):
    complete = "complete"
    partial = "partial"
    missing = "missing"
    not_applicable = "not_applicable"


class HowToObtain(StrEnum):
    vendor_download = "vendor_download"  # published on the maker's site
    vendor_request = "vendor_request"    # sent by the maker on request
    with_purchase = "with_purchase"      # delivered with the unit
    nda = "nda"                          # under a non-disclosure agreement
    open_repository = "open_repository"  # in an open design repository
    measure = "measure"                  # not documented; measure on the unit
    unknown = "unknown"


class AdapterBlank(StrEnum):
    none = "none"
    load_board = "load_board"
    power_system = "power_system"
    computer = "computer"


class VerificationStatus(StrEnum):
    not_started = "not_started"
    designed = "designed"
    built = "built"
    tested = "tested"


class SizeClass(StrEnum):
    U1 = "1U"
    U2 = "2U"
    U3 = "3U"
    U4 = "4U"  # custom size only
    U6 = "6U"
    U12 = "12U"


class BusType(StrEnum):
    i2c = "i2c"
    can = "can"
    uart = "uart"
    rs422 = "rs422"
    rs485 = "rs485"
    spi = "spi"
    spacewire = "spacewire"
    ethernet = "ethernet"
    lvds = "lvds"
    usb = "usb"
    analogue = "analogue"
    discrete = "discrete"
    other = "other"


class Fitted(StrEnum):
    """State of a pull-up set or a terminator on a board."""

    fitted = "fitted"
    not_fitted = "not_fitted"
    optional = "optional"  # selectable by link or order option
    unknown = "unknown"


class ProtocolFamily(StrEnum):
    register_map = "register_map"              # A: I2C or SPI register map
    command_response = "command_response"      # B: binary command and reply
    ascii = "ascii"                            # C: text protocol
    csp = "csp"                                # D: CSP ports or parameter tables
    binary_framed = "binary_framed"            # E: framed serial with CRC
    canopen = "canopen"                        # F: CANopen object dictionary or SpaceCAN
    analogue_discrete = "analogue_discrete"    # G: ADC channel, PWM, pulse
    unknown = "unknown"


class Framing(StrEnum):
    none = "none"
    slip_crc16_ccitt = "slip_crc16_ccitt"
    esc_1f_som_eom = "esc_1f_som_eom"
    sync_len_crc32 = "sync_len_crc32"
    ubx = "ubx"
    ascii_line_crc32 = "ascii_line_crc32"
    ascii_bracket_crc16_xmodem = "ascii_bracket_crc16_xmodem"
    csp = "csp"
    custom = "custom"


class TransactionPattern(StrEnum):
    write_then_read = "write_then_read"
    poll_until_flag = "poll_until_flag"
    start_wait_fetch = "start_wait_fetch"
    read_modify_write = "read_modify_write"
    arm_then_act = "arm_then_act"
    periodic_kick = "periodic_kick"
    stream_parse = "stream_parse"
    custom = "custom"


class InhibitKind(StrEnum):
    rbf = "rbf"
    kill = "kill"
    separation = "separation"
    other = "other"


class MechanicalAdapterKind(StrEnum):
    end_adapter = "end_adapter"
    mid_stack_tie = "mid_stack_tie"
    unit_tray = "unit_tray"
    panel_bracket = "panel_bracket"


class Decision(StrEnum):
    """State of a profile parameter."""

    decided = "decided"
    undecided = "undecided"


LANGUAGES = ("en", "fr")
