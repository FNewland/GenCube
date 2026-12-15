"""Helpers for turning vendor signal names and pin tables into the controlled vocabulary.

``guess_function`` is a heuristic for importers. Its result is recorded beside the
vendor's own name and must be reviewed; a name it cannot place becomes OTHER.
"""

from __future__ import annotations

import re

from .vocab import Direction, Fitting, SignalFunction as F

_RULES: list[tuple[str, F]] = [
    (r"^(N/?C|NOT[ _]CONNECTED|DNC|-)$", F.NC),
    (r"RESERVED|RSVD|^USER|SPARE|UNUSED|DO[ _]NOT[ _]CONNECT", F.RESERVED),
    (r"ENA_PWR", F.SW_EN),
    (r"I2C[_ -]?(B|2)[_ -]?(SDA|DATA)|SDA[_ -]?(B|2)$", F.I2C_B_SDA),
    (r"I2C[_ -]?(B|2)[_ -]?(SCL|SCK|CLK)|SCL[_ -]?(B|2)$", F.I2C_B_SCL),
    (r"SDA|I2C.*DATA", F.I2C_A_SDA),
    (r"SCL|I2C.*(SCK|CLK|CLOCK)", F.I2C_A_SCL),
    (r"CAN[_ -]?(B|2)[_ -]?(L|LOW|-)$|CAN(B|2)L$|CAN2-$", F.CAN_B_L),
    (r"CAN[_ -]?(B|2)[_ -]?(H|HIGH|\+)$|CAN(B|2)H$|CAN2\+$", F.CAN_B_H),
    (r"CAN.*(_L|LOW|-)$|CANL$|CAN1?-$", F.CAN_A_L),
    (r"CAN.*(_H|HIGH|\+)$|CANH$|CAN1?\+$", F.CAN_A_H),
    (r"^CAN[ _-]?(A|1)?$", F.CAN_A_UNSPEC),  # the source names the bus and not the line
    (r"RBF", F.INH_RBF),
    (r"DEP(LOY)?_?SW|^DS_[AB]$|SEPARATION|SEP_SW", F.INH_SEP),
    (r"KILL|^KS(_|$)", F.INH_KILL),
    (r"^AGND$|ANALOG.*(GND|GROUND)", F.AGND),
    (r"CHASSIS|SHIELD", F.CHASSIS),
    (r"GND|GROUND|^B-$|RETURN|^RTN$", F.GND),
    (r"^\+?5V0?(_SYS|_BUS|_MAIN|_OUT|_IN)?$|^SUP_5V0?$|^VCC_5V0?$|^PWR_PERM$|^VD1_IN$", F.P5V),
    (r"^\+?3V3(_SYS|_BUS|_MAIN|_OUT|_IN|#\d)?$|^SUP_3V3$|^VCC_3V3$|^VCC_SYS$", F.P3V3),
    (r"^V_?BATT?(_IN|_OUT|_\d)?$|^SUPPLY_IN$|^BATT?$|^VCC_BAT$|^PWR_BAT|^BAT_RAW$|^VBAT_RAW$|^RAW_POWER$", F.VBAT),
    (r"^OUT-?\d|_OUT_CH\d|^PWR_\d+$|SWITCHED|^V_?SW", F.SW_OUT),
    (r"^\+?\d+V\d*(_|$)|^EPS_\d|^VCC_\d", F.P_OTHER),
    (r"JTAG|SWD|SWCLK|^T(DI|DO|CK|MS)$|DEBUG|SBW", F.DEBUG),
    (r"RS-?4(22|85)|^(RX|TX)_?[PN]$", F.RS4XX),
    (r"USB|LVDS|SPW|SPACEWIRE|ETH|^D[+-]$|^[DS](IN|OUT)_[PN]$", F.HS_DATA),
    (r"SPI.*(CLK|SCK)|^SCK\d*$", F.SPI_SCK),
    (r"MOSI|^SDO\d*$", F.SPI_MOSI),
    (r"MISO|^SDI\d*$", F.SPI_MISO),
    (r"SPI.*(CS|SS)|^N?CS\d*$|^SS$", F.SPI_CS),
    (r"PPS", F.PPS),
    (r"SHUTDOWN|^~SD$", F.SHUTDOWN),
    (r"RESET|(^|_)N?RST", F.RESET),
    (r"UART.*TO_BUS", F.UART_TX),
    (r"UART.*FROM_BUS", F.UART_RX),
    (r"UART.*TX|TXD|(^|_)TX\d*$|UTX", F.UART_TX),
    (r"UART.*RX|RXD|(^|_)RX\d*$|URX", F.UART_RX),
    (r"^(RF|ANT)(_|$)|COAX", F.RF),
    (r"(^|_)ADC\d*(_|$)|ANALOG|^TEMP|VREF|SENSE|THERM", F.ANALOG),
    (r"CHARGE|CHRG|VBACKUP|BKP|^VCC|^VIN|^VDD|SOLAR|^\+?\d+V\d*|^SUP_|^EPS_\d|POWER|PWR|^V\d", F.P_OTHER),
    (r"^IO[._]?\d|GPIO|GIO|CPLD|^P[A-K]\d+|_EN$|^EN_|ENABLE|IRQ|INT$", F.GPIO),
]
_COMPILED = [(re.compile(pattern), function) for pattern, function in _RULES]


def guess_function(vendor_name: str, note: str | None = None) -> F:
    """Guess the signal function from the vendor's signal name (and, failing that, its note)."""
    for text in (vendor_name, note):
        if not text:
            continue
        name = str(text).strip().upper()
        for pattern, function in _COMPILED:
            if pattern.search(name):
                return function
    return F.OTHER


_DIRECTIONS = {
    "in": Direction.in_, "input": Direction.in_, "out": Direction.out, "output": Direction.out,
    "bidir": Direction.bidir, "io": Direction.bidir, "i/o": Direction.bidir, "open-collector": Direction.bidir,
    "out-from-master": Direction.out, "passive": Direction.passive, "analog": Direction.passive,
}


def parse_direction(text: object) -> Direction:
    return _DIRECTIONS.get(str(text).strip().lower(), Direction.unknown) if text is not None else Direction.unknown


def parse_fitting(text: object) -> Fitting:
    word = str(text).strip().lower() if text is not None else ""
    if word in ("default", "fixed"):
        return Fitting.fixed
    if word in ("optional", "jumper", "option", "configurable", "selectable"):
        return Fitting.optional
    return Fitting.unknown


_RANGE = re.compile(r"^\s*(-?\d+(?:\.\d+)?)\s*(?:-|to|\.\.)\s*(-?\d+(?:\.\d+)?)\s*V?\s*$", re.I)


def parse_voltage_range(text: object) -> list[float] | None:
    """Parse '6.0-8.4 V' into [6.0, 8.4]. Anything less plain (two ranges, 'typical', a bare level) gives None."""
    if isinstance(text, (list, tuple)) and len(text) == 2 and all(isinstance(x, (int, float)) for x in text):
        return [float(text[0]), float(text[1])]
    if not isinstance(text, str):
        return None
    m = _RANGE.match(text)
    if not m:
        return None
    lo, hi = float(m.group(1)), float(m.group(2))
    return [lo, hi] if lo <= hi else None


_STACK_RANGE = re.compile(r"^(H[12])-(\d+)\s*\.\.\s*(?:H[12]-)?(\d+)$")
_NUM_RANGE = re.compile(r"^(\d+)\s*(?:-|\.\.)\s*(\d+)$")
_NAME_RANGE = re.compile(r"^(.*?)(\d+)\s*\.\.\s*(.*?)(\d+)$")


def expand_pin_key(key: object) -> list[str]:
    """Expand 'H1-1..H1-24' or '1-4' into single pin names. A plain key comes back unchanged."""
    text = str(key).strip()
    m = _STACK_RANGE.match(text)
    if m:
        lo, hi = int(m.group(2)), int(m.group(3))
        return [f"{m.group(1)}-{n}" for n in range(lo, hi + 1)]
    m = _NUM_RANGE.match(text)
    if m and int(m.group(1)) < int(m.group(2)):
        return [str(n) for n in range(int(m.group(1)), int(m.group(2)) + 1)]
    return [text]


def expand_signal_name(name: object, count: int) -> list[str]:
    """Expand 'IO.23..IO.0' over ``count`` pins; a name that is not a matching range is repeated."""
    text = str(name)
    m = _NAME_RANGE.match(text)
    if m and count > 1:
        first, last = int(m.group(2)), int(m.group(4))
        step = 1 if last >= first else -1
        numbers = list(range(first, last + step, step))
        if len(numbers) == count:
            return [f"{m.group(1)}{n}" for n in numbers]
    return [text] * count
