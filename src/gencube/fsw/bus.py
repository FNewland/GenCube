"""A virtual bus with virtual time, for running unit simulators without hardware.

One class serves every transport. Datagram buses (I2C, SPI, CAN, CSP) carry one message per
write and per read. Stream buses (UART, RS-422, RS-485) carry bytes; a read returns what has
arrived. Analogue and discrete lines go through ``io``. Every transfer is logged, so a
transcript can be replayed against another implementation.
"""

from __future__ import annotations

from typing import Any

STREAM_BUSES = ("uart", "rs422", "rs485", "usb")


class BusError(Exception):
    """No device answers at the address."""


class VirtualClock:
    def __init__(self) -> None:
        self.now_ms = 0.0

    def sleep(self, ms: float) -> None:
        if ms and ms > 0:
            self.now_ms += float(ms)


class VirtualBus:
    def __init__(self, kind: str = "i2c", clock: VirtualClock | None = None):
        self.kind = str(kind)
        self.clock = clock or VirtualClock()
        self.devices: dict[Any, Any] = {}
        self.log: list[tuple] = []

    @property
    def is_stream(self) -> bool:
        return self.kind in STREAM_BUSES

    def attach(self, device: Any, address: Any = None) -> None:
        self.devices[None if self.is_stream else address] = device

    def _device(self, address: Any):
        key = None if self.is_stream else address
        if key not in self.devices:
            raise BusError(f"no device at {address!r} on the {self.kind} bus")
        return self.devices[key]

    def write(self, address: Any, data: bytes) -> None:
        data = bytes(data)
        self.log.append(("w", address, data, self.clock.now_ms))
        self._device(address).bus_write(data, self.clock.now_ms)

    def read(self, address: Any, n: int | None = None) -> bytes:
        data = bytes(self._device(address).bus_read(n, self.clock.now_ms))
        self.log.append(("r", address, data, self.clock.now_ms, n))
        return data

    def io(self, address: Any, kind: str, channel: int, value: float | None = None) -> float | None:
        out = self._device(address).bus_io(kind, int(channel), value, self.clock.now_ms)
        self.log.append(("io", address, kind, int(channel), value, out, self.clock.now_ms))
        return out
