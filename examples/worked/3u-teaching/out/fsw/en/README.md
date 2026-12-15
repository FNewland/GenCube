# Flight software configuration of GenCube worked example: 3U teaching mission

Written by gencube.fsw 0.1 from mission.yaml and the unit records of its parts. Generate again after any change; do not edit by hand.

- `units.yaml`: unit list with bus, address and where the address came from
- `mode_table.yaml`: which units are on in each mode, as far as the mission file says
- `fdir_limits.yaml`: limit table skeleton; every limit and action is empty until the team sets it
- `housekeeping.yaml`: housekeeping structures, their parameters and rates
- `dictionary.yaml`: command, telemetry and event identifiers as generated
- `pus_mapping.yaml`: PUS-C service and subservice of every command and report, with the rule (pus_mapping.md)
- `xtce`: XTCE 1.2 ground database
- `fprime`: F Prime components, tables, topology fragment and the GenCube library
- `simulators`: one Python unit simulator per unit record
- `HOOKS.md`: list of hand-written hook points
- `report.yaml`: validation results, missing records, what was and was not checked

This configuration is incomplete: 6 unit(s) use a synthetic stand-in record in place of the record of the real unit.

Synthetic stand-in records are used for: eps, mtq, radio, sun, antenna, payload. They describe no real product and must be replaced by the records of the real units.

The generated components need a bus driver for each transport on the chosen computer. On a vendor on-board computer those drivers come from the vendor under the vendor's terms. Generated C++ has not been compiled by the generator.

Notice: information on vendor terms, licences and export control in this output is not guaranteed and must be checked with the vendor or the authority concerned.
