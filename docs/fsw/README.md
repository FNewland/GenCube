# Flight software generation (`gencube.fsw`)

Français : [README.fr.md](README.fr.md)

Owner ruling: F Prime, table-driven device managers generated from YAML unit records, PUS-C at the ground boundary, XTCE for the ground database.

A unit's command and telemetry protocol is a data file, a `UnitProtocol` record (`gencube.protocol/1`, see `docs/CORE_SCHEMA.md`). From that file the package checks the description, runs it in Python against a simulator, and writes the flight and ground products. The same record feeds every product, so the device manager, the simulator and the ground database describe the same bytes.

## Commands

```
python -m gencube.fsw list                         # unit records of both tiers
python -m gencube.fsw classes                      # generic unit classes
python -m gencube.fsw validate [RECORD ...]        # check records (ids or files); --strict makes class gaps errors
python -m gencube.fsw roundtrip [RECORD ...]       # reference encoder and decoder against a simulator of the record
python -m gencube.fsw simulator RECORD -o DIR      # Python simulator stub
python -m gencube.fsw unit RECORD -o DIR           # F Prime device manager of one record
python -m gencube.fsw mission MISSION.yaml -o DIR [--bindings FILE] [--fprime-root F_PRIME_CHECKOUT]
python -m gencube.fsw golden -o DIR --run          # C++ core checked against the Python reference
python -m gencube.fsw import-research              # private records from research note 09
```

Global options come first: `--lang en|fr`, `--private DIR`, `--public-only`, `--root DIR`.

## Data in `data/protocols/`

| File | Content |
|---|---|
| `framings.yaml` | Closed lists: framings with their parameters, checksum rules, field types, protocol families A to G with the buses and framings each may use |
| `patterns.yaml` | Closed list of transaction patterns with their roles and parameters |
| `classes/*.yaml` | Generic interface per unit class: the base set of every unit, then power system, battery, UHF radio (two shapes: frame modem, network node), S-band or X-band transmitter, antenna release, magnetorquer, reaction wheel, sun sensor, star tracker, magnetometer, GNSS, integrated attitude control, camera, and propulsion as a proposal. Each operation and telemetry field has a type, a unit and a description in English and French |
| `pus_mapping.yaml` | Rule that maps commands and reports onto PUS-C services |
| `units/*.yaml` | Public unit records: synthetic units (one or more per protocol family, labelled as such) and open records |

Open records in the repository: `st.lis3mdl` (register map read from an Apache-2.0 Zephyr driver), `ublox.ubx-nav-pvt` (UBX frame and the NAV-PVT message, from an Apache-2.0 Zephyr header), `nmea0183.gga-rmc` (GGA and RMC sentences, from the gpsd project's public description). Their confidence is `second_hand`: check them against the manufacturer's document before flight use.

## How to describe a new unit

Start from `examples/fsw/new_unit_example.yaml`. Work through the unit's interface document in this order.

1. **Identity and class.** `id` (same id as the catalogue part when there is one, so the mission generator finds the record by itself), `unit_class`, `family`. Give `provenance` with the source document and a confidence word.
2. **Transport.** One entry per way of connecting the unit: bus, address when it is fixed, speed. An entry can name the option-sheet choice that selects it (`option: "interface=i2c"`).
3. **Framing.** Pick a style from `framings.yaml` and set `checksum` and `endian`. A framing that is not in the list is `custom` with a hook name, and the hook is code.
4. **Timing.** `min_gap_ms`, `reply_delay_ms`, `timeout_ms`, `retries`, and the watchdog command with its period when the unit has one.
5. **Commands.** Name, `code` (bytes; a text template with `{argument}` places for a text protocol; `kind:channels` such as `pwm:0,1,2` for analogue and discrete lines), arguments in order with type, unit and conversion, and the reply when there is one. `reply_len: 0` states an empty acknowledgement.
6. **Telemetry.** Name, `request`, `reply_len`, fields with type, `offset` or `bits`, unit and conversion, and `period_s` for polling.
7. **Class mapping.** Put `class_op` on a command and `class_field` on a field to tie them to the class interface. Argument names must be those of the class operation; units must be those of the class. `class_interface` maps operations that are served by a telemetry item (`get_status: status`). Anything left unmapped stays a unit-specific item.
8. **Patterns.** Add the multi-step transactions from the closed list with their roles. Anything else is `custom` with a hook.

Family notes: for CSP the first code byte is the destination port and the rest is the start of the payload; a table read is a telemetry item whose request carries the maker's table-read header. For CANopen the code is index high byte, index low byte, sub-index. For UBX the code is class then identifier. Field types: `u8` to `i64`, `u24`, `i24`, `f32`, `f64`, `bool`, `bytes[N]`, `string[N]`, arrays such as `u16[6]`, bit fields with `bits: [first, last]`; in text replies `hex[N]`, `dec`, `float`, `text`.

Then:

```
python -m gencube.fsw validate my.unit.yaml
python -m gencube.fsw roundtrip my.unit.yaml
```

`validate` reports errors (the record cannot be used), warnings (gaps against the class interface) and notes (hooks that will be hand-written). `roundtrip` builds a simulator from the record and drives it with the reference encoder and decoder: every telemetry field, every command, every pattern and three fault cases. It proves the record is self-consistent. It does not prove the record matches the hardware: that takes a bench test against the unit.

A record taken from a vendor document, or from code under vendor copyright, belongs in the private store (`<private store>/protocols/<id>.yaml`), never in the repository. The generators refuse to write output made from a private record under the repository.

## What is generated

`python -m gencube.fsw mission MISSION.yaml -o OUT` writes:

| Output | Content |
|---|---|
| `units.yaml` | Units of the mission, their record, bus, bus instance and address, and where the address came from (bindings, part record or unit record) |
| `mode_table.yaml` | Units on or off in each mode. Taken from the mission's power per mode; `null` where the mission file does not say |
| `fdir_limits.yaml` | Limit table skeleton: one row per unit for silence, one per class-mapped voltage, current, temperature or rate. Limits, counts and actions are empty for the team to fill |
| `housekeeping.yaml` | One housekeeping structure per telemetry item: identifier, period, parameters with raw type, unit and calibration |
| `dictionary.yaml` | Command opcodes, telemetry and event identifiers as generated |
| `pus_mapping.yaml`, `pus_mapping.md` | Service and subservice of every command and report, with the rule |
| `xtce/<mission>.xtce.xml` | XTCE 1.2 database: parameters with calibrators, housekeeping containers, commands |
| `fprime/Components/<Unit>Manager/` | FPP component, C++ skeleton, constant tables for the core, CMake file |
| `fprime/Top/units.fpp` | Instances, bus driver instances and connections |
| `fprime/GenCube/`, `fprime/lib/gencube_dm/` | Copy of the hand-written library the components need |
| `simulators/` | One Python simulator per unit record |
| `HOOKS.md` | Every place where code must be written by hand |
| `report.yaml`, `README.md` | Validation results, units without a record and what to upload, what was checked |

A bindings file (`examples/fsw/bindings_demo_3u.yaml`) gives what the part records do not: the unit record of a part, its bus instance and address, and units that are not catalogue parts (a sensor chip on a custom board). A part without a unit record is listed in the report with the vendor document to upload, and the design is marked incomplete. Nothing is invented for it. A unit bound to a synthetic stand-in record (`stand_in: true`) is generated, listed under `stand_ins` in `report.yaml`, and also leaves the configuration marked incomplete: a stand-in describes no real unit.

### PUS-C mapping rule

Each telemetry item is a housekeeping structure: TM[3,25], enabled, disabled and requested once with TC[3,5], TC[3,6] and TC[3,27]. A command with an effect is a function, TC[8,1], with function identifier `unit number * 256 + command number`. A command that sets a stored value is also a parameter, TC[20,3]. A request for values is a one-shot report of the structure that holds them. Raw pass-through uses the device access service, TC[2,7], TC[2,8] and TM[2,9]. A multi-step transaction is one function. Requests are acknowledged with service 1; device manager events are reports of service 5; FDIR limits are monitoring definitions of service 12.

The numbers were written from background knowledge of ECSS-E-ST-70-41C and were not re-read against the standard. `pus_mapping.yaml` carries confidence `assumed` until someone checks each row. The layout of the PUS secondary headers in the XTCE file (7-byte time field, 16-bit identifiers) is also an assumption. Whether PUS-C packets are built on board or translated on the ground is open for the architecture review.

## What stays hand-written

- **Custom patterns**: mode machines and sequences that the closed list does not cover (the order of estimator and controller modes of an attitude control unit, standby then firing of a thruster). The component has one branch per hook in `on_custom()`.
- **Bulk transfer**: images, files and firmware. No two makers share a transfer protocol.
- **Vendor curves**: conversions with per-serial-number constants. The value stays raw until the curve is written.
- **Class conversions**: where the unit gives another quantity than the class asks for (geodetic position for an Earth-fixed class field, quadrant voltages for sun angles).
- **Custom framings**: any framing outside the closed list, except NMEA 0183, which ships with the software.
- **CANopen units**: the Python reference runs expedited SDO transfers; the C++ core has no object-dictionary stack.
- **Raw pass-through** and byte-string arguments in the F Prime skeleton.
- **Bus drivers** for the chosen computer, and everything a vendor on-board computer needs from its vendor.
- **Limits and actions** of the FDIR table, and the on/off choices the mission file leaves open.

`HOOKS.md` in the output lists these per unit.

## What was verified, and what was not

| Check | Status |
|---|---|
| Round trip of every public record through its generated simulator stub | Run in the tests (16 records) |
| Framing and checksum properties (round trip, stream cutting, resynchronisation, one flipped bit) | Run in the tests with `hypothesis`; standard check values for every CRC |
| Validator: each kind of mistake of the test list is caught, with messages in both languages | Run in the tests |
| XTCE against the XTCE 1.2 schema | Run when the schema file is on the machine (`GENCUBE_XTCE_XSD` or `~/.gencube/cache/xtce/SpaceSystemV1.2.xsd`, with `xml.xsd` beside it). The schema is not shipped in the repository. Structure tests always run |
| Generated FPP with `fpp-check` | Run when `fpp-check` and an F Prime checkout (`FPRIME_ROOT`) are present. Passed with FPP 4.0.0a2 against the F Prime commit of 14 December 2026 |
| Handler declarations of the C++ skeletons | Compared with the base classes written by `fpp-to-cpp`, same conditions |
| C++ core (`fsw/lib/gencube_dm`) | Compiled with g++ and compared with the Python reference: request frames, reply decoding and the bus transcript of every pattern, for 16 records |
| Generated F Prime C++ skeletons | **Not compiled.** No F Prime deployment was built. Expect to fix compile errors on first use |
| Any real unit | **Not tested.** No hardware was used |

## Unit families with no public command set

For these families no command set was found in a public document or an open driver (research note 09, section 8.3). GenCube can hold an empty, schema-valid record and a driver shell for them. The holder of the interface document fills the record in the private store; publishing it needs the vendor's written consent.

- Integrated attitude control: CubeSpace Gen 2 (CubeADCS, CubeWheel, CubeSense, CubeStar), Blue Canyon XACT, AAC Hyperion iADCS, Tensor Tech
- Wheels, star trackers and sensors: AAC Hyperion RW and ST, NewSpace Systems wheels and sensors, SkyFox piNAV, AAC Hyperion GNSS200 (beyond its NMEA output)
- Power: AAC Clyde Space Starbuck-Nano, current EnduroSat power systems
- Radios: current EnduroSat S-band and X-band units, Syrlinks (documents on request; the frame style is known from one open handler), Satlab SRS-4, IQ Spacecom XLink, ISISPACE TXS (API shape only), GomSpace AX2150, NanoAvionics UHF radio
- Propulsion: Enpulsion, ThrustMe, Dawn Aerospace, GomSpace NanoProp, NanoAvionics propulsion
- Cameras and payloads: Simera Sense, Dragonfly Aerospace, AAC Hyperion IM200, GomSpace NanoCam

Units whose command set is known only through a customer's open driver or a vendor document (ISISPACE AntS, iMTQ, TRXVU and iEPS, GomSpace P31u, BPX and AX100, Clyde Space 3G EPS, EnduroSat EPS I, CubeSpace Gen 1, Rocket Lab wheels and star tracker, arcsec Sagitta, SolarMEMS nanoSSOC-D60, CPUT STX, NanoAvionics EPS) are imported as private records by `import-research`. They hold command names and codes only, with confidence `extracted` or `second_hand`; argument layouts, replies and timing are still to be filled from the documents.

Notice: information on vendor terms, licences and export control in this document is not guaranteed and must be checked with the vendor or the authority concerned.
