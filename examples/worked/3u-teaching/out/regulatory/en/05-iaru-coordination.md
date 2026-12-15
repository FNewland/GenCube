# IARU amateur satellite frequency coordination request

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** International Amateur Radio Union (IARU), Satellite Frequency Coordination Panel. The IARU is not a regulator: the national administration authorises the station.
- **Applies** undecided from the data given. Only when the mission uses amateur-satellite bands.
- **How it is submitted:** The request form (version 40, in force since 15 May 2020; earlier versions are refused) is sent to satcoord@iaru.org. This document lists the values to carry into that form. Send it early, ideally just after preliminary design review.
- **Source of the field list:** IARU Amateur Satellite Coordination Request, instructions, Form version 40, 15 May 2020 (https://www.iaru.org/wp-content/uploads/2019/12/instructions_iaru_amateur_satellite_coordination_request.pdf). Confidence of the record: confirmed. Field list taken from GenCube research note 02 (15 December 2026), section C.1. Section numbers are those of the form as recorded there; sections 7 to 10 were not recorded.
- **Generated:** 2026-12-15
- **Fields:** filled 11, missing 26, to write 3, not applicable 0

## 0. Document control

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Date of the request | 2026-12-15 | filled |  | mission | Form section 0; confirmed |
| Version of this request | 0.1 | filled |  | mission | Form section 0; confirmed |

## 1. Spacecraft

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Spacecraft name, as in the API | TEACH3U | filled |  | mission | Form section 1; confirmed |
| Notifying administration | CAN | filled |  | platform | Form section 1; confirmed |
| API/A number, or the date the API was sent to the administration |  | missing | `inputs.filings.itu_api.reference` | mission | Form section 1; confirmed |

## 2. Licensee

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Prospective space station licensee (a licensed radio amateur responsible for the transmitter) |  | missing | `organisation.amateur.licensee_name` | organisation | Form section 2; confirmed |
| Call sign of the licensee |  | missing | `organisation.amateur.call_sign` | organisation | Form section 2; confirmed |
| Licensee email |  | missing | `organisation.amateur.email` | organisation | Form section 2; confirmed |

## 3. Organisations

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Organisation (club, university, school) |  | missing | `organisation.legal_name` | organisation | Form section 3; confirmed |
| National amateur radio society consulted *In Canada the IARU member society is Radio Amateurs of Canada.* |  | missing | `organisation.amateur.national_society` | organisation | Form section 3; confirmed |
| AMSAT organisation consulted |  | missing | `organisation.amateur.amsat_organisation` | organisation | Form section 3; confirmed |

## 4. Mission and spectrum

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Mission type (amateur, educational or both) | educational; research; earth_observation | filled |  | mission | Form section 4; confirmed |
| Description of the amateur component |  | missing | `inputs.purpose.amateur_component` | mission | Form section 4; confirmed |
| Bands, per link | ttc: UHF; data-down: S | filled |  | mission | Form section 4; confirmed |
| Proposed transmit frequencies (MHz), per link *Proposed by the applicant and settled by the panel.* | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Form section 4; confirmed |
| Tuning range and step, per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.tuning_range`, `inputs.links.data-down.tuning_range` | platform | Form section 4; confirmed |
| EIRP (W), per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.eirp_dbw`, `inputs.links.data-down.eirp_dbw` | platform | Form section 4; confirmed |
| Emission designator, per link | ttc: 15K4F1D; data-down: 2M00G1D | filled |  | platform | Form section 4; confirmed |
| Plain description of the emission, per link | ttc: Gaussian minimum-shift keying, data; data-down: quadrature phase-shift keying, data | filled |  | platform | Form section 4; confirmed |
| Service area |  | missing | `inputs.platform.service_area` | platform | Form section 4; confirmed |
| Satellite receiver system noise temperature (K) | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.noise_temperature_k`, `inputs.links.data-down.noise_temperature_k` | platform | Form section 4; confirmed |
| Satellite antenna gain (dBi), per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.antenna_gain_dbi`, `inputs.links.data-down.antenna_gain_dbi` | platform | Form section 4; confirmed |
| Satellite antenna pattern, per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.antenna_pattern`, `inputs.links.data-down.antenna_pattern` | platform | Form section 4; confirmed |
| Physical structure | 3U CubeSat, GenCube backbone profile GC-A | filled |  | platform | Form section 4; confirmed |
| Functional description |  | missing | `inputs.platform.description` | platform | Form section 4; confirmed |
| Power budget |  | missing | `inputs.analysis.power_budget_reference` | platform | Form section 4; confirmed |

## 5. Telecommand

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Telecommand frequencies (MHz) | ttc: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz` | mission | Form section 5; confirmed |
| Telecommand emission designator | ttc: 15K4F1D | filled |  | platform | Form section 5; confirmed |
| Description of the telecommand cipher *Amateur signals are unencrypted except telecommand.* |  | missing | `inputs.platform.command_cipher` | platform | Form section 5; confirmed |
| Telecommand link budget |  | missing | `inputs.analysis.link_budget_reference` | mission | Form section 5; confirmed |
| Positive transmitter shut-off |  | missing | `inputs.platform.transmitter_shutoff` | platform | Form section 5; confirmed |
| Telecommand stations, with call sign and location |  | missing | `organisation.earth_stations.name` | organisation | Form section 5; confirmed |
| Call sign of each telecommand station |  | missing | `organisation.earth_stations.call_sign` | organisation | Form section 5; confirmed |
| Turn-off procedure (optional) (optional) |  | to write | written or signed by the team | platform | Form section 5; confirmed |

## 6. Telemetry

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Telemetry frequencies (MHz) | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Form section 6; confirmed |
| Telemetry emission designator | ttc: 15K4F1D; data-down: 2M00G1D | filled |  | platform | Form section 6; confirmed |
| Telemetry link budget |  | missing | `inputs.analysis.link_budget_reference` | mission | Form section 6; confirmed |
| URL of the published telemetry formats and equations *Modulation and telemetry formats are published before launch.* |  | missing | `inputs.purpose.formats_published_url` | platform | Form section 6; confirmed |

## 11, 12. Declaration and signature

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Declaration of consistency with the Radio Regulations |  | to write | written or signed by the team | mission | Form sections 11 and 12; confirmed |
| Licensee signature and date |  | to write | written or signed by the team | mission | Form sections 11 and 12; confirmed |

## What stays for the team to write

These items have no data path. The team writes, attaches or signs them.

- Turn-off procedure (optional)
- Declaration of consistency with the Radio Regulations
- Licensee signature and date

## Fees

Amounts as read on the dates shown. Check the current amount with the authority.

- no amount: no fee stated by the IARU. Confidence of the record: confirmed.
