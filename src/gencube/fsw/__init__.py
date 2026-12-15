"""GenCube flight software generation (stream D).

Unit protocols are data (``gencube.protocol/1`` records). This package checks them against
the closed lists in ``data/protocols/``, executes them in Python (reference encoder and
decoder, unit simulators) and generates the F Prime device managers, the XTCE ground
database, the PUS-C mapping table and the flight-software configuration tree of a mission.
"""

from .spec import ClassInterface, Spec, load_spec
from .records import ProtocolStore
from .validate import Finding, validate_protocol
from .engine import ReplyError, Session, UnitSilent
from .bus import BusError, VirtualBus, VirtualClock
from .simrt import UnitSimulator

__all__ = [
    "BusError", "ClassInterface", "Finding", "ProtocolStore", "ReplyError", "Session", "Spec", "UnitSilent",
    "UnitSimulator", "VirtualBus", "VirtualClock", "load_spec", "validate_protocol",
]

GENERATOR = "gencube.fsw 0.1"
