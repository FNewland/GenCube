# PUS-C mapping of the unit commands and telemetry

Service and subservice numbers were written from background knowledge of ECSS-E-ST-70-41C and were not re-read against the standard. Treat every row as an assumption until it is checked.

## Mapping rule

- Each telemetry item of a unit is one housekeeping structure, reported periodically at the item's rate.
- `test`: A liveness check is a function request; its success is told by the verification reports.
- `action`: A command with an effect on the unit is a function request.
- `parameter`: A command that sets a stored value is also reachable as a parameter of the unit.
- `query`: A request for values is a one-shot report of the housekeeping structure that holds them.
- `raw`: Raw pass-through goes through the device access service.
- A unit command with no class operation is a function request in the unit's own range.
- A multi-step transaction is one function request; the device manager runs the steps.
- Every request is acknowledged by the request verification service.
- Device manager events are event reports; the severity sets the subservice.
- Limits of the FDIR table are parameter monitoring definitions.

## Identifiers

- `unit_number`: Units are numbered from 1 in the order of the mission's unit list.
- `function_id` (`unit_number * 256 + command_number`): Function identifier of TC[8,1]; commands are numbered from 1 in record order.
- `structure_id` (`unit_number * 256 + item_number`): Housekeeping structure identifier; telemetry items are numbered from 1 in record order.
- `parameter_id` (`unit_number * 4096 + field_number`): Parameter identifier; fields are numbered from 1 across the unit.
- `device_id` (`unit_number`): Device identifier used by the device access service.

## Table

| Unit | Item | Kind | Class operation | Packet | Service request or report | Identifier |
|---|---|---|---|---|---|---|
| eps | ping | test | ping | TC[8,1] | perform a function | function_id = 257 |
| eps | reset | action | reset | TC[8,1] | perform a function | function_id = 258 |
| eps | set_output | action | set_output | TC[8,1] | perform a function | function_id = 259 |
| eps | kick | action | kick_watchdog | TC[8,1] | perform a function | function_id = 260 |
| eps | status | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 257 |
| eps | status | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 257 |
| eps | status | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 257 |
| eps | status | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 257 |
| eps | hk | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 258 |
| eps | hk | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 258 |
| eps | hk | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 258 |
| eps | hk | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 258 |
| eps | status | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 257 |
| eps | hk | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 258 |
| eps | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 1 |
| eps | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 1 |
| eps | raw | raw | raw | TM[2,9] | physical device data report | device_id = 1 |
| eps | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 1 |
| eps | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 1 |
| eps | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 1 |
| eps | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 1 |
| eps | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 1 |
| mtq | noop | test | ping | TC[8,1] | perform a function | function_id = 513 |
| mtq | reset | action | reset | TC[8,1] | perform a function | function_id = 514 |
| mtq | stop | action | stop | TC[8,1] | perform a function | function_id = 515 |
| mtq | start_measurement | unit_specific |  | TC[8,1] | perform a function | function_id = 516 |
| mtq | set_dipole | action | set_dipole | TC[8,1] | perform a function | function_id = 517 |
| mtq | start_measurement_and_fetch | pattern |  | TC[8,1] | perform a function | function_id = 518 |
| mtq | state | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 513 |
| mtq | state | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 513 |
| mtq | state | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 513 |
| mtq | state | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 513 |
| mtq | coil_currents | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 514 |
| mtq | coil_currents | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 514 |
| mtq | coil_currents | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 514 |
| mtq | coil_currents | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 514 |
| mtq | coil_temperatures | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 515 |
| mtq | coil_temperatures | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 515 |
| mtq | coil_temperatures | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 515 |
| mtq | coil_temperatures | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 515 |
| mtq | state | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 513 |
| mtq | coil_currents | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 514 |
| mtq | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 2 |
| mtq | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 2 |
| mtq | raw | raw | raw | TM[2,9] | physical device data report | device_id = 2 |
| mtq | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 2 |
| mtq | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 2 |
| mtq | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 2 |
| mtq | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 2 |
| mtq | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 2 |
| radio | ping | test | ping | TC[8,1] | perform a function | function_id = 769 |
| radio | reset | action | reset | TC[8,1] | perform a function | function_id = 770 |
| radio | ground_watchdog_reset | action | kick_watchdog | TC[8,1] | perform a function | function_id = 771 |
| radio | set_beacon | action | set_beacon | TC[8,1] | perform a function | function_id = 772 |
| radio | clear_beacon | action | clear_beacon | TC[8,1] | perform a function | function_id = 773 |
| radio | set_tx_bitrate | parameter | set_tx_bitrate | TC[8,1] | perform a function | function_id = 774 |
| radio | set_tx_bitrate | parameter | set_tx_bitrate | TC[20,3] | set parameter values | parameter_id = 14342 |
| radio | hk_table | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 769 |
| radio | hk_table | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 769 |
| radio | hk_table | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 769 |
| radio | hk_table | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 769 |
| radio | hk_table | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 769 |
| radio | hk_table | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 769 |
| radio | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 3 |
| radio | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 3 |
| radio | raw | raw | raw | TM[2,9] | physical device data report | device_id = 3 |
| radio | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 3 |
| radio | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 3 |
| radio | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 3 |
| radio | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 3 |
| radio | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 3 |
| sun | set_power | unit_specific |  | TC[8,1] | perform a function | function_id = 1025 |
| sun | run_sun_angles_from_quadrants | pattern |  | TC[8,1] | perform a function | function_id = 1026 |
| sun | quadrants | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1025 |
| sun | quadrants | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1025 |
| sun | quadrants | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1025 |
| sun | quadrants | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1025 |
| sun | temperature | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1026 |
| sun | temperature | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1026 |
| sun | temperature | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1026 |
| sun | temperature | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1026 |
| sun | quadrants | query | ping | TC[3,27] | generate a one-shot report | structure_id = 1025 |
| sun | quadrants | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 1025 |
| sun | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 4 |
| sun | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 4 |
| sun | raw | raw | raw | TM[2,9] | physical device data report | device_id = 4 |
| sun | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 4 |
| sun | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 4 |
| sun | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 4 |
| sun | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 4 |
| sun | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 4 |
| antenna | arm | action | arm | TC[8,1] | perform a function | function_id = 1281 |
| antenna | disarm | action | disarm | TC[8,1] | perform a function | function_id = 1282 |
| antenna | deploy | action | deploy | TC[8,1] | perform a function | function_id = 1283 |
| antenna | cancel | action | cancel | TC[8,1] | perform a function | function_id = 1284 |
| antenna | kick | action | kick_watchdog | TC[8,1] | perform a function | function_id = 1285 |
| antenna | reset | action | reset | TC[8,1] | perform a function | function_id = 1286 |
| antenna | deploy_armed | pattern |  | TC[8,1] | perform a function | function_id = 1287 |
| antenna | status | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1281 |
| antenna | status | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1281 |
| antenna | status | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1281 |
| antenna | status | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | temperature | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1282 |
| antenna | temperature | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1282 |
| antenna | temperature | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1282 |
| antenna | temperature | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1282 |
| antenna | status | query | ping | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | status | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | status | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 5 |
| antenna | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 5 |
| antenna | raw | raw | raw | TM[2,9] | physical device data report | device_id = 5 |
| antenna | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 5 |
| antenna | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 5 |
| antenna | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 5 |
| antenna | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 5 |
| antenna | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 5 |
| payload | configure | parameter | configure | TC[8,1] | perform a function | function_id = 1537 |
| payload | configure | parameter | configure | TC[20,3] | set parameter values | parameter_id = 26625 |
| payload | capture | action | capture | TC[8,1] | perform a function | function_id = 1538 |
| payload | delete_image | action | delete_image | TC[8,1] | perform a function | function_id = 1539 |
| payload | reset | action | reset | TC[8,1] | perform a function | function_id = 1540 |
| payload | run_image_block_transfer | pattern |  | TC[8,1] | perform a function | function_id = 1541 |
| payload | status | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1537 |
| payload | status | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1537 |
| payload | status | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1537 |
| payload | status | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | status | query | ping | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | status | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | status | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 6 |
| payload | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 6 |
| payload | raw | raw | raw | TM[2,9] | physical device data report | device_id = 6 |
| payload | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 6 |
| payload | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 6 |
| payload | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 6 |
| payload | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 6 |
| payload | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 6 |
