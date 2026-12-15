# Remote sensing space system operating licence application (RSSSA, Global Affairs Canada)

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** Global Affairs Canada, Space Regulatory Section
- **Applies** yes. When the satellite can sense the surface of the Earth with electromagnetic waves. The Act, the Regulations and the guide give no resolution, mass or CubeSat threshold. Global Affairs Canada decides case by case whether a given sensor is in scope, and the pre-application consultation settles it.
- **How it is submitted:** The application is a document package; there is no application form. Contact a licensing officer first (RSSSA-LSTS@international.gc.ca). Global Affairs Canada then sets the track: a complete application (guide Annex C) or a reduced multi-stage application (guide Annex D, marked as under review in the copy read).
- **Source of the field list:** Remote Sensing Space Systems Regulations, SOR/2007-66, Schedule 1, Not amended since 2007 (https://laws-lois.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html). Confidence of the record: confirmed. Item list paraphrased in GenCube research note 02 (15 December 2026), section D.3. Supporting documents from the operating licence application guide, version 2.1, 16 October 2023, Annex A.
- **Generated:** 2026-12-15
- **Fields:** filled 10, missing 45, to write 7, not applicable 0

## Applicant (items 1 to 6, 8)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Item 1: applicant name |  | missing | `organisation.legal_name` | organisation | Schedule 1, item 1; confirmed |
| Item 1: applicant contact information |  | missing | `organisation.address` | organisation | Schedule 1, item 1; confirmed |
| Item 2: proposed contact person |  | missing | `organisation.contacts.rsssa.name` | organisation | Schedule 1, item 2; confirmed |
| Item 3: security forms for the contact person (TBS/SCT 330-23, 330-47, 330-60 and RCMP form C216-C) *Personal forms. The person completes them; GenCube stores none of their content.* |  | to write | written or signed by the team | organisation | Schedule 1, item 3; confirmed |
| Item 4: incorporation or registration documents (non-government applicants) |  | missing | `organisation.incorporation.number` | organisation | Schedule 1, item 4; confirmed |
| Item 4: chief executive officer and directors |  | missing | `organisation.ownership.directors` | organisation | Schedule 1, item 4; confirmed |
| Item 4: officers responsible for operations |  | missing | `organisation.ownership.operations_officers` | organisation | Schedule 1, item 4; confirmed |
| Item 4: owners of 10% or more, and controlling persons |  | missing | `organisation.ownership.owners_10_percent` | organisation | Schedule 1, item 4; confirmed |
| Item 5: secured creditors |  | missing | `organisation.ownership.secured_creditors` | organisation | Schedule 1, item 5; confirmed |
| Item 6: creditors owed more than 5% of total debt |  | missing | `organisation.ownership.creditors_over_5_percent` | organisation | Schedule 1, item 6; confirmed |
| Item 8: address where records are kept |  | missing | `organisation.records_address` | organisation | Schedule 1, item 8; confirmed |

## Data communication (item 7)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Item 7: plans for communicating raw data and products, including access for sensed states and any preferred or exclusive access |  | missing | `inputs.data_policy.communication_plan` | mission | Schedule 1, item 7; confirmed |

## System, launch and orbit (items 9 to 11)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Item 9: system name | GenCube worked example: 3U teaching mission | filled |  | mission | Schedule 1, item 9; confirmed |
| Item 9: system description | A 3U teaching spacecraft with a team-built camera on a tray. A worked example of the product line; not a flight design. | filled |  | mission | Schedule 1, item 9; confirmed |
| Item 9: number of satellites | 1 | filled |  | mission | Schedule 1, item 9; confirmed |
| Item 9: operational dates |  | missing | `inputs.schedule.entry_into_service` | mission | Schedule 1, item 9; confirmed |
| Item 9: mission life (years) | 0.5 | filled |  | mission | Schedule 1, item 9; confirmed |
| Item 10: launch date | 2029-06-15 | filled |  | mission | Schedule 1, item 10; confirmed |
| Item 10: launch vehicle |  | missing | `inputs.launch.vehicle` | mission | Schedule 1, item 10; confirmed |
| Item 10: launch site |  | missing | `inputs.launch.site` | mission | Schedule 1, item 10; confirmed |
| Item 11: nominal orbit, apogee and perigee altitudes (km) | 450 x 450 km | filled |  | mission | Schedule 1, item 11; confirmed |
| Item 11: inclination (degrees) |  | missing | `mission.orbit.inclination_deg` | mission | Schedule 1, item 11; confirmed |
| Item 11: orbit tolerances |  | missing | `inputs.orbit.tolerances` | mission | Schedule 1, item 11; confirmed |
| Item 11: orbital period (minutes) | 93.59 | filled |  | mission | Schedule 1, item 11; confirmed |
| Item 11: repeat cycle |  | missing | `inputs.orbit.repeat_cycle` | mission | Schedule 1, item 11; confirmed |
| Item 11: equator crossing time (sun-synchronous orbit) | 10:30 | filled |  | mission | Schedule 1, item 11; confirmed |

## Satellite disposal (item 12)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Item 12: debris hazard and mitigation strategy |  | missing | `inputs.debris.mitigation_strategy` | platform | Schedule 1, item 12; confirmed |
| Item 12: disposal method | Natural decay from 450 km; no propulsion and no disposal device. | filled |  | platform | Schedule 1, item 12; confirmed |
| Item 12: reliability of the disposal method |  | missing | `inputs.debris.disposal_reliability` | platform | Schedule 1, item 12; confirmed |
| Item 12: duration of disposal (years) | 3.49 | filled |  | mission | Schedule 1, item 12; confirmed |
| Item 12: probability of loss of life |  | missing | `inputs.debris.casualty_probability` | mission | Schedule 1, item 12; confirmed |
| Item 12: debris expected to reach the Earth, and impact area |  | missing | `inputs.debris.surviving_debris` | mission | Schedule 1, item 12; confirmed |
| Item 12: hazardous materials |  | missing | `inputs.platform.hazardous_materials` | platform | Schedule 1, item 12; confirmed |
| Item 12: disposal orbits |  | missing | `inputs.debris.disposal_orbit` | mission | Schedule 1, item 12; confirmed |
| Item 12: debris from normal operations, break-ups and collisions |  | missing | `inputs.debris.operational_debris` | platform | Schedule 1, item 12; confirmed |

## Satellite technical description (item 13)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Item 13: satellite drawing |  | missing | `inputs.platform.drawing_reference` | platform | Schedule 1, item 13; confirmed |
| Item 13: data handling |  | missing | `inputs.platform.data_handling` | platform | Schedule 1, item 13; confirmed |
| Item 13: navigation and attitude control |  | missing | `inputs.platform.attitude_control` | platform | Schedule 1, item 13; confirmed |
| Item 13: propulsion, including disposal propellant |  | missing | `inputs.platform.propulsion_description` | platform | Schedule 1, item 13; confirmed |
| Item 13: sensor modes |  | missing | `inputs.payload_sensor.modes` | platform | Schedule 1, item 13; confirmed |
| Item 13: sensor resolution at the mission altitude (m) |  | missing | `inputs.payload_sensor.resolution_m` | mission | Schedule 1, item 13; confirmed |
| Item 13: spectral bands and polarisation |  | missing | `inputs.payload_sensor.spectral_bands` | platform | Schedule 1, item 13; confirmed |
| Item 13: field of view (degrees) |  | missing | `inputs.payload_sensor.field_of_view_deg` | platform | Schedule 1, item 13; confirmed |
| Item 13: geolocation accuracy and calibration |  | missing | `inputs.payload_sensor.geolocation_accuracy` | platform | Schedule 1, item 13; confirmed |
| Item 13: minimum time from acquisition to delivery |  | missing | `inputs.data_policy.minimum_delivery_time` | mission | Schedule 1, item 13; confirmed |

## Command protection plan (items 14 to 21)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Items 14 to 21: command protection plan (strategy; facilities and locations; block diagrams with station coordinates and masks; uplink architecture, protocols, encryption and key management; command formats and prioritisation; step-by-step flow; personnel, physical and information security; priority-access and interruption measures) *Written by the team. Keys and cipher detail never enter GenCube files.* |  | missing | `organisation.security.command_protection_plan_reference` | platform | Schedule 1, items 14 to 21; confirmed |
| Item 15: command facilities and their locations |  | missing | `organisation.earth_stations.name` | organisation | Schedule 1, item 15; confirmed |
| Item 16: telemetry, tracking and command station latitudes |  | missing | `organisation.earth_stations.latitude_deg` | organisation | Schedule 1, item 16; confirmed |
| Item 17: uplink frequencies (MHz) | ttc: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz` | mission | Schedule 1, item 17; confirmed |

## Data protection plan (items 22 to 30)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Items 22 to 29: data protection plan (strategy; facilities; block diagrams with ground station coordinates and masks; downlink architecture, encryption and key management; raw data and product formats and processing that alters image quality; flow diagram; protective measures; measures to honour licence restrictions) |  | missing | `organisation.security.data_protection_plan_reference` | platform | Schedule 1, items 22 to 29; confirmed |
| Item 25: downlink frequencies (MHz) | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Schedule 1, item 25; confirmed |
| Item 30: one combined command and data protection plan (option) (optional) |  | missing | `organisation.security.combined_plan` | organisation | Schedule 1, item 30; confirmed |

## Affiliated entities and system participants (items 31, 32)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Item 31: affiliated entities and their roles |  | missing | `organisation.ownership.affiliated_entities` | mission | Schedule 1, item 31; confirmed |
| Item 32: system participants (for example a third-party ground station operator), with facilities and a copy of each agreement |  | missing | `inputs.data_policy.system_participants` | mission | Schedule 1, item 32; confirmed |

## Supporting documents (guide, Annex A)

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| System disposal plan with guarantee arrangements (Act, section 9) |  | to write | written or signed by the team | mission | Guide, Annex A; confirmed |
| ISED radiocommunication licence (reference) |  | missing | `inputs.filings.ised_space_station.reference` | mission | Guide, Annex A; confirmed |
| ITU registration (reference) |  | missing | `inputs.filings.itu_api.reference` | mission | Guide, Annex A; confirmed |
| Encryption methodology |  | to write | written or signed by the team | platform | Guide, Annex A; confirmed |
| Network plan and equipment list |  | to write | written or signed by the team | platform | Guide, Annex A; confirmed |
| Ground station drawings, municipal permits, environmental approval |  | to write | written or signed by the team | platform | Guide, Annex A; confirmed |
| End-user licence agreement |  | to write | written or signed by the team | mission | Guide, Annex A; confirmed |
| Data disposal plan |  | to write | written or signed by the team | platform | Guide, Annex A; confirmed |

## What stays for the team to write

These items have no data path. The team writes, attaches or signs them.

- Item 3: security forms for the contact person (TBS/SCT 330-23, 330-47, 330-60 and RCMP form C216-C)
- System disposal plan with guarantee arrangements (Act, section 9)
- Encryption methodology
- Network plan and equipment list
- Ground station drawings, municipal permits, environmental approval
- End-user licence agreement
- Data disposal plan

## Fees

Amounts as read on the dates shown. Check the current amount with the authority.

- no amount: no application fee found in the Regulations or the guide. Confidence of the record: unknown.

## Pending law and policy

None of the following is in force, and none of it is applied in this pack.

- **ISED consultation on a potential Space Act** Published 20 to 22 October 2026; comments due 21 December 2026. Known through law-firm and trade-press summaries; the ISED page and document number were not located. Mission-based licensing; debris, collision avoidance and disposal could move out of spectrum licence conditions; insurance, indemnification and liability limits are among the topics. Described as leaving existing processes in place for now.
- **Review of the Remote Sensing Space Systems Regulations** Global Affairs Canada lists the Regulations as under review, intended result amendment, timing 'medium term' (page modified 29 May 2025). Next statutory review due in 2027. No amendment made as of the dates read. Could change the application contents and the reduced application track (guide Annex D is marked as under review).

## Contacts

- Licensing officer: RSSSA-LSTS@international.gc.ca
