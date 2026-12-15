# Earth station spectrum licence and site approval (ISED, CPC-2-6-01)

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** Innovation, Science and Economic Development Canada (ISED)
- **Applies** undecided from the data given. One application for each Canadian station that does telemetry, telecommand or control, amateur bands included. A station abroad is licensed by its host country.
- **How it is submitted:** Filed online in ISED's Spectrum Management System, no earlier than two years before the in-service date. Licences expire on 31 March and renew for 12 months.
- **Source of the field list:** CPC-2-6-01, Spectrum licences and site approvals for earth stations requiring site approval, Issue 6, September 2023 (https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/289). Confidence of the record: confirmed. Field list taken from GenCube research note 02 (15 December 2026), section A.5 (Annex A of the CPC).
- **Generated:** 2026-12-15
- **Fields:** filled 7, missing 39, to write 2, not applicable 0

## Licence

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Applicant (legal name) |  | missing | `organisation.legal_name` | organisation | Annex A, Licence; confirmed |
| Contact person |  | missing | `organisation.contacts.regulatory.name` | organisation | Annex A, Licence; confirmed |
| Contact email |  | missing | `organisation.contacts.regulatory.email` | organisation | Annex A, Licence; confirmed |
| Certificate of incorporation |  | missing | `organisation.incorporation.number` | organisation | Annex A, Licence; confirmed |
| Confirmation from the satellite operator of an agreement to communicate |  | to write | written or signed by the team | mission | Annex A, Licence; confirmed |
| Developmental licence or not | yes | filled |  | mission | Annex A, Licence; confirmed |
| Start date |  | missing | `inputs.schedule.earth_station_start` | mission | Annex A, Licence; confirmed |
| Term requested |  | missing | `inputs.schedule.earth_station_term` | mission | Annex A, Licence; confirmed |
| Satellite or constellation name | GenCube worked example: 3U teaching mission | filled |  | mission | Annex A, Licence; confirmed |
| Lower frequency limit of each link (MHz) | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Annex A, Licence; confirmed |
| Upper frequency limit of each link (MHz) | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Annex A, Licence; confirmed |

## Site

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Station name |  | missing | `organisation.earth_stations.name` | platform | Annex A, Site; confirmed |
| Municipality |  | missing | `organisation.earth_stations.municipality` | platform | Annex A, Site; confirmed |
| Address or site name |  | missing | `organisation.earth_stations.address` | platform | Annex A, Site; confirmed |
| ITU class of station |  | missing | `organisation.earth_stations.itu_class_of_station` | platform | Annex A, Site; confirmed |
| Latitude, WGS84, to 0.1 second |  | missing | `organisation.earth_stations.latitude_deg` | platform | Annex A, Site; confirmed |
| Longitude, WGS84, to 0.1 second |  | missing | `organisation.earth_stations.longitude_deg` | platform | Annex A, Site; confirmed |
| Ground elevation (m) |  | missing | `organisation.earth_stations.ground_elevation_m` | platform | Annex A, Site; confirmed |
| Operating radius, for a transportable station (km) |  | missing (may not apply) | `organisation.earth_stations.operating_radius_km` | platform | Annex A, Site; confirmed |
| Associated space station | GenCube worked example: 3U teaching mission | filled |  | mission | Annex A, Site; confirmed |

## Antenna

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Antenna centre height (m) |  | missing | `organisation.earth_stations.antenna.centre_height_m` | platform | Annex A, Antenna; confirmed |
| Azimuth range (degrees) |  | missing | `organisation.earth_stations.antenna.azimuth_range_deg` | platform | Annex A, Antenna; confirmed |
| Elevation range (degrees); upper limits for a non-geostationary system |  | missing | `organisation.earth_stations.antenna.elevation_range_deg` | platform | Annex A, Antenna; confirmed |
| Antenna diameter (m) |  | missing | `organisation.earth_stations.antenna.diameter_m` | platform | Annex A, Antenna; confirmed |
| Transmit gain (dBi) |  | missing | `organisation.earth_stations.antenna.tx_gain_dbi` | platform | Annex A, Antenna; confirmed |
| Receive gain (dBi) |  | missing | `organisation.earth_stations.antenna.rx_gain_dbi` | platform | Annex A, Antenna; confirmed |
| Half-power beamwidth (degrees) |  | missing | `organisation.earth_stations.antenna.beamwidth_deg` | platform | Annex A, Antenna; confirmed |
| ITU reference pattern or measured diagram |  | missing | `organisation.earth_stations.antenna.pattern` | platform | Annex A, Antenna; confirmed |

## Transmitter and receiver

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Carrier frequency of each link (MHz) | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Annex A, Transmitter/receiver; confirmed |
| Polarisation of each link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.polarisation`, `inputs.links.data-down.polarisation` | platform | Annex A, Transmitter/receiver; confirmed |
| Occupied bandwidth of each link (kHz) | ttc: 15.36; data-down: 2000 | filled |  | platform | Annex A, Transmitter/receiver; confirmed |
| Emission designator of each link | ttc: 15K4F1D; data-down: 2M00G1D | filled |  | platform | Annex A, Transmitter/receiver; confirmed |
| Modulation of each link | ttc: GMSK; data-down: QPSK | filled |  | platform | Annex A, Transmitter/receiver; confirmed |
| Bit rate of each link (bit/s) | ttc: 9600; data-down: 1e+06 | filled |  | platform | Annex A, Transmitter/receiver; confirmed |
| Station transmitter power (W) |  | missing | `organisation.earth_stations.radio.tx_power_w` | platform | Annex A, Transmitter/receiver; confirmed |
| Station power density limit |  | missing | `organisation.earth_stations.radio.power_density_dbw_hz` | platform | Annex A, Transmitter/receiver; confirmed |
| Receiver system noise temperature (K) |  | missing | `organisation.earth_stations.radio.noise_temperature_k` | platform | Annex A, Transmitter/receiver; confirmed |
| Carrier-to-noise ratio (dB) |  | missing | `organisation.earth_stations.radio.c_n_db` | platform | Annex A, Transmitter/receiver; confirmed |

## Coordination

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Nature of service |  | missing | `organisation.earth_stations.nature_of_service` | platform | Annex A, Coordination; confirmed |
| Coordination area diagrams, if available |  | to write | written or signed by the team | platform | Annex A, Coordination; confirmed |

## Attestations

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Attestation: SRSP-101 |  | missing | `organisation.earth_stations.attestations.srsp_101` | platform | Annex A, Attestations; confirmed |
| Attestation: SRSP-102 |  | missing | `organisation.earth_stations.attestations.srsp_102` | platform | Annex A, Attestations; confirmed |
| Attestation: Safety Code 6 (radio-frequency exposure) |  | missing | `organisation.earth_stations.attestations.safety_code_6` | platform | Annex A, Attestations; confirmed |
| Attestation: CPC-2-0-03 land-use consultation, with land-use approval before site approval |  | missing | `organisation.earth_stations.attestations.cpc_2_0_03_land_use` | platform | Annex A, Attestations; confirmed |
| Technical data certified by a provincially licensed engineer |  | missing | `organisation.earth_stations.attestations.engineer_certification` | platform | Annex A, Attestations; confirmed |
| Electromagnetic compatibility study |  | missing | `organisation.earth_stations.attestations.emc_study` | platform | Annex A, Attestations; confirmed |
| Attestation: Impact Assessment Act |  | missing | `organisation.earth_stations.attestations.impact_assessment` | platform | Annex A, Attestations; confirmed |
| Attestation: Transport Canada and NAV CANADA |  | missing | `organisation.earth_stations.attestations.transport_canada_nav_canada` | platform | Annex A, Attestations; confirmed |

## What stays for the team to write

These items have no data path. The team writes, attaches or signs them.

- Confirmation from the satellite operator of an agreement to communicate
- Coordination area diagrams, if available

## Fees

Amounts as read on the dates shown. Check the current amount with the authority.

- 2,180.83 CAD: site-approved earth station at or below 1 GHz, per MHz, per year (2026-2027). Confidence of the record: confirmed.
- 109.04 CAD: above 1 GHz to 3.4 GHz, per MHz, per year (2026-2027). Confidence of the record: confirmed.
- 21.80 CAD: above 3.4 GHz to 7.075 GHz, per MHz, per year (2026-2027). Confidence of the record: confirmed.
- 10.90 CAD: above 7.075 GHz to 17.3 GHz, per MHz, per year (2026-2027). Confidence of the record: confirmed.
- 174.47 CAD: minimum, developmental or amateur radio service, flat, per band, per year; no extra fee for site approval (2026-2027). Confidence of the record: confirmed.

## Pending law and policy

None of the following is in force, and none of it is applied in this pack.

- **ISED licensing framework for 2025-2110 MHz and 2200-2290 MHz** Consultation closed 4 November 2026; final framework targeted for spring 2027. Covers launch vehicles and in-orbit servicing in the S-band. Relevant to a mission that uses S-band telemetry, tracking and command.
