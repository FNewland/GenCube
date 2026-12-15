# ITU filing inputs: advance publication and notification (sent by ISED)

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** ITU Radiocommunication Bureau, through ISED as the notifying administration
- **Applies** yes. A non-geostationary network in bands not subject to coordination files an API under No. 9.1, then a notification under Article 11. Only the administration can file.
- **How it is submitted:** The data are captured in the BR software (SpaceCap for the notice database, GIMS for diagrams), validated, and sent through ITU e-Submission by way of ISED. The deliverable is a database in the BR format, so this document is a data sheet for entry in SpaceCap. Software versions should be checked on the BR page before use.
- **Source of the field list:** ITU BR presentation, WRS-22: Submission of API and notification, networks not subject to coordination; Radio Regulations Appendix 4, 2022 (https://www.itu.int/en/ITU-R/space/WRS22space/WRS-22_Submissiton%20of%20API%20and%20Notification%20not%20subj%20to%20coord%20_Ellie%202022%201025.pdf). Confidence of the record: confirmed. Element list taken from GenCube research note 02 (15 December 2026), sections B.1 and B.2. Appendix 4 item numbers are given only where the note records them.
- **Generated:** 2026-12-15
- **Fields:** filled 13, missing 24, to write 0, not applicable 10

## Variant: Standard route: API, then notification

- API to be sent not earlier than seven years and preferably not later than two years before bringing into use.
- Other administrations have four months to comment after publication (No. 9.3).
- Notification within seven years of API receipt. Sent together with the API, it is dated no earlier than four months after API publication.
- A BR enquiry must be answered within 30 days, or the filing takes a new receipt date.

## Notice level

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Satellite network name (ITU-registered name) | TEACH3U | filled |  | mission | Appendix 4, notice-level items; confirmed |
| Notifying administration | CAN | filled |  | platform | Appendix 4, notice-level items; confirmed |
| Operating agency code |  | missing | `organisation.licensee.itu_operating_agency` | organisation | Appendix 4, notice-level items; confirmed |
| ITU e-Submission user ID (obtained through ISED) |  | missing | `organisation.licensee.itu_esubmission_id` | organisation | s.5.2; confirmed |
| Short-duration mission flag | no | filled |  | mission | Appendix 4, A.1.g; confirmed |
| Constellation flag | no | filled |  | mission | Appendix 4, notice-level items; confirmed |
| Date of bringing into use (notification) |  | missing | `inputs.schedule.entry_into_service` | mission | Appendix 4, notice-level items; confirmed |
| Period of validity (notification), years | 0.5 | filled |  | mission | Appendix 4, notice-level items; confirmed |

## Orbit

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Reference body | Earth | filled |  | platform | Appendix 4, A.4.b; confirmed |
| Number of orbital planes | 1 | filled |  | mission | Appendix 4, A.4.b; confirmed |
| Inclination (degrees) |  | missing | `mission.orbit.inclination_deg` | mission | Appendix 4, A.4.b; confirmed |
| Apogee altitude (km) | 450 | filled |  | mission | Appendix 4, A.4.b; confirmed |
| Perigee altitude (km) | 450 | filled |  | mission | Appendix 4, A.4.b; confirmed |
| Satellites per plane | 1 | filled |  | mission | Appendix 4, A.4.b; confirmed |
| Sun-synchronous flag | yes | filled |  | mission | Appendix 4, A.4.b; confirmed |
| Initial phase angle (constellations) |  | not applicable |  | mission | Appendix 4, A.4.b; confirmed |
| Argument of perigee (when apogee differs from perigee) |  | not applicable |  | mission | Appendix 4, A.4.b; confirmed |
| Longitude of the ascending node (constellations) |  | not applicable |  | mission | Appendix 4, A.4.b; confirmed |

## Beams

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Transmit or receive beam designation, per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.beam`, `inputs.links.data-down.beam` | platform | Appendix 4, beam items; confirmed |
| Satellite antenna gain, per link (dBi) | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.antenna_gain_dbi`, `inputs.links.data-down.antenna_gain_dbi` | platform | Appendix 4, beam items; confirmed |
| Co-polar radiation pattern: Antenna Pattern Library ID, or a GIMS diagram with gain from 0 to 180 degrees off axis | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.antenna_pattern`, `inputs.links.data-down.antenna_pattern` | platform | Appendix 4, beam items; confirmed |

## Frequency assignment groups

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Frequency range, lower limit (MHz), per link (API) *The BR advises filing a reasonably wide band in the API: a frequency outside the filed band needs a new or modified API.* | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.api_range_mhz`, `inputs.links.data-down.api_range_mhz` | mission | Appendix 4, group items; confirmed |
| Frequency range, upper limit (MHz), per link (API) | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.api_range_mhz`, `inputs.links.data-down.api_range_mhz` | mission | Appendix 4, group items; confirmed |
| Assigned frequency (MHz), per link (notification) | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Appendix 4, group items; confirmed |
| Assigned bandwidth (kHz), per link (notification) | ttc: 15.36; data-down: 2000 | filled |  | mission | Appendix 4, group items; confirmed |
| Class of station, per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.class_of_station`, `inputs.links.data-down.class_of_station` | mission | Appendix 4, group items; confirmed |
| Nature of service, per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.nature_of_service`, `inputs.links.data-down.nature_of_service` | mission | Appendix 4, group items; confirmed |
| Polarisation, per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.polarisation`, `inputs.links.data-down.polarisation` | platform | Appendix 4, group items; confirmed |

## Emissions

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Emission designator, per link | ttc: 15K4F1D; data-down: 2M00G1D | filled |  | platform | Appendix 4, emission items; confirmed |
| Carrier frequency (MHz), per link | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Appendix 4, emission items; confirmed |
| Maximum total peak power (W), per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.tx_power_w`, `inputs.links.data-down.tx_power_w` | platform | Appendix 4, emission items; confirmed |
| Maximum power density (dBW/Hz), per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.power_density_dbw_hz`, `inputs.links.data-down.power_density_dbw_hz` | platform | Appendix 4, emission items; confirmed |

## Service area

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Service area (captured as a GIMS diagram and linked by number) |  | missing | `inputs.platform.service_area` | platform | Appendix 4, service area; confirmed |

## Associated earth stations

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Earth station name |  | missing | `organisation.earth_stations.name` | platform | Appendix 4, associated earth station items; confirmed |
| Country |  | missing | `organisation.earth_stations.country` | platform | Appendix 4, associated earth station items; confirmed |
| Latitude (must lie in the stated country) |  | missing | `organisation.earth_stations.latitude_deg` | platform | Appendix 4, associated earth station items; confirmed |
| Longitude |  | missing | `organisation.earth_stations.longitude_deg` | platform | Appendix 4, associated earth station items; confirmed |
| Antenna gain (dBi) |  | missing | `organisation.earth_stations.antenna.tx_gain_dbi` | platform | Appendix 4, associated earth station items; confirmed |
| Antenna pattern |  | missing | `organisation.earth_stations.antenna.pattern` | platform | Appendix 4, associated earth station items; confirmed |
| Receiving system noise temperature (K) |  | missing | `organisation.earth_stations.radio.noise_temperature_k` | platform | Appendix 4, associated earth station items; confirmed |

## Associated space stations

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| ITU network name of the other end of an inter-satellite link |  | not applicable |  | mission | Appendix 4, associated space station items; confirmed |

## Sensors (Earth exploration-satellite service)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Active sensor: transmit power, pulse length, pulse repetition frequency, receiver noise bandwidth, noise temperature |  | not applicable |  | platform | Appendix 4, sensor items; confirmed |
| Passive sensor: observed bandwidth and sensitivity |  | not applicable |  | platform | Appendix 4, sensor items; confirmed |

## Short-duration mission commitments

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Commitment under item A.24.a (notification) |  | not applicable |  | mission | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmed |
| Number of satellites (at most 10) |  | not applicable |  | mission | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmed |
| Period of validity (at most three years from launch) |  | not applicable |  | mission | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmed |
| Means of ceasing emissions at once |  | not applicable |  | platform | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmed |

## Fees

Amounts as read on the dates shown. Check the current amount with the authority.

- 570.00 CHF: API, network not subject to coordination, flat (Council Decision 482) (2024). Confidence of the record: confirmed. Read in 2024 BR slides. Whether the amount changed after the 2024-2025 review of Decision 482 is unknown.
- 7,030.00 CHF: notification, non-geostationary network not subject to coordination (category N4), flat (2024). Confidence of the record: confirmed. Same caveat as the API amount. Payment is due six months from the invoice date; unpaid filings are cancelled.
- 0.00 CHF: filing that contains the amateur-satellite service alone: not charged. Confidence of the record: confirmed.
