# Space station spectrum licence application (ISED, CPC-2-6-02)

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** Innovation, Science and Economic Development Canada (ISED)
- **Applies** yes. Needed before any Canadian satellite operates, in every satellite service, amateur included.
- **How it is submitted:** Filed online in ISED's Spectrum Management System. ISED uses no numbered paper form for this application.
- **Source of the field list:** CPC-2-6-02, Licensing of Space Stations, Issue 7, April 2026 (https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/learn-more/key-documents/procedures/client-procedures-circulars-cpc/cpc-2-6-02-licensing-space-stations). Confidence of the record: confirmed. Field list taken from GenCube research note 02 (15 December 2026), section A.4. Clause numbers below section level were not recorded there.
- **Generated:** 2026-12-15
- **Fields:** filled 13, missing 42, to write 3, not applicable 1

## General

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Applicant (legal name) |  | missing | `organisation.legal_name` | organisation | s.5, General; confirmed |
| Applicant address |  | missing | `organisation.address` | organisation | s.5, General; confirmed |
| Contact person |  | missing | `organisation.contacts.regulatory.name` | organisation | s.5, General; confirmed |
| Contact email |  | missing | `organisation.contacts.regulatory.email` | organisation | s.5, General; confirmed |
| Contact telephone |  | missing | `organisation.contacts.regulatory.phone` | organisation | s.5, General; confirmed |
| Satellite or system name | GenCube worked example: 3U teaching mission | filled |  | mission | s.5, General; confirmed |
| Licence category requested (standard, developmental, temporary) *Taken from the route recommendation. ISED decides the category.* | developmental | filled |  | mission | s.7.1.2, s.7.3, s.7.4; confirmed |
| Frequencies requested, per band | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | s.5, General; confirmed |
| Amount of spectrum per band (kHz) | ttc: 15.36; data-down: 2000 | filled |  | mission | s.5, General; confirmed |
| Direction of each link | ttc: both; data-down: downlink | filled |  | mission | s.5, General; confirmed |
| Orbit type | sso | filled |  | mission | s.5, General; confirmed |
| Radio service of each link | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].service`, `mission.radio_plan[data-down].service` | mission | s.5, General; confirmed |
| Service areas |  | missing | `inputs.platform.service_area` | platform | s.5, General; confirmed |
| Capacity *Written for commercial systems; a non-commercial CubeSat would normally mark it not applicable or ask for a waiver (unconfirmed).* |  | missing | `inputs.platform.capacity_statement` | platform | s.5, General; unknown |
| Entry-into-service date |  | missing | `inputs.schedule.entry_into_service` | mission | s.5, General; confirmed |
| Expected life (years) | 0.5 | filled |  | mission | s.5, General; confirmed |

## Eligibility

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Statement of eligibility under section 9 of the Radiocommunication Regulations *Eligibility cannot be waived.* |  | missing | `organisation.eligibility_statement` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmed |
| Name of incorporation |  | missing | `organisation.incorporation.name` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmed |
| Date of incorporation |  | missing | `organisation.incorporation.date` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmed |
| Jurisdiction of incorporation |  | missing | `organisation.incorporation.jurisdiction` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmed |
| Incorporation number |  | missing | `organisation.incorporation.number` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmed |

## Canadian direction and control

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Location of the control facility (network operations centre) |  | missing | `organisation.control_centre.address` | organisation | s.5, Canadian direction and control; Annex B; confirmed |
| Country of the control centre |  | missing | `organisation.control_centre.country` | organisation | s.5, Canadian direction and control; Annex B; confirmed |
| Statement that Canadian staff are able to command the satellite |  | missing | `organisation.control_centre.canadian_staff_statement` | organisation | s.5, Canadian direction and control; Annex B; confirmed |
| Primary telemetry, tracking and command stations |  | missing | `organisation.earth_stations.name` | organisation | s.5, Canadian direction and control; Annex B; confirmed |
| Country of each station |  | missing | `organisation.earth_stations.country` | organisation | s.5, Canadian direction and control; Annex B; confirmed |
| Letter and contract for third-party facilities (Annex B) |  | missing (may not apply) | `organisation.control_centre.third_party_agreement` | mission | s.5, Canadian direction and control; Annex B; confirmed |

## Spectrum compliance

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Statement of conformity with Radio Regulations Articles 3, 4, 5, 21 and 22, the footnotes, and ITU and SFCG resolutions *The pack lists the allocation and footnotes of each requested band; the team writes the statement.* |  | to write | written or signed by the team | platform | s.5, Spectrum compliance; confirmed |
| Allocation and footnotes matched to each link | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | s.5, Spectrum compliance; confirmed |

## Technical plan

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| System architecture |  | missing | `inputs.platform.description` | platform | s.5, Technical plan; confirmed |
| Ground facilities |  | missing | `mission.ground_stations.name` | mission | s.5, Technical plan; confirmed |
| Coverage and beam maps |  | missing | `inputs.platform.coverage_statement` | platform | s.5, Technical plan; confirmed |
| Number of satellites | 1 | filled |  | mission | s.5, Technical plan; confirmed |
| Number of orbital planes | 1 | filled |  | mission | s.5, Technical plan; confirmed |
| Inclination (degrees) |  | missing | `mission.orbit.inclination_deg` | mission | s.5, Technical plan; confirmed |
| Apogee altitude (km) | 450 | filled |  | mission | s.5, Technical plan; confirmed |
| Perigee altitude (km) | 450 | filled |  | mission | s.5, Technical plan; confirmed |
| Right ascension or longitude of the ascending node *A rideshare fixes this late; state the expected value and update it.* |  | missing | `inputs.orbit.raan_deg` | mission | s.5, Technical plan; confirmed |
| Initial phase angle |  | missing | `inputs.orbit.initial_phase_deg` | mission | s.5, Technical plan; confirmed |
| Argument of perigee |  | missing | `inputs.orbit.argument_of_perigee_deg` | mission | s.5, Technical plan; confirmed |
| Smallest dimension of the satellite, deployables excluded (cm) | 10 | filled |  | platform | D9; confirmed |

## Collision avoidance

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Collision avoidance method |  | missing | `inputs.debris.avoidance_method` | platform | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmed |
| Propulsion statement (required when apogee exceeds 600 km) |  | not applicable |  | platform | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmed |
| Collision probability with objects larger than 10 cm |  | missing | `inputs.debris.collision_probability_large` | mission | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmed |
| Collision probability with smaller debris |  | missing | `inputs.debris.collision_probability_small` | mission | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmed |

## Debris mitigation plan

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| De-orbit method, in operational detail | Natural decay from 450 km; no propulsion and no disposal device. | filled |  | platform | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmed |
| Time in orbit after end of operational life (years) | 3.49 | filled |  | mission | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmed |
| Probability of successful disposal |  | missing | `inputs.debris.disposal_reliability` | platform | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmed |
| Orbital environment assessment: satellites within 30 km of the proposed orbit |  | missing | `inputs.debris.objects_within_30km` | mission | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmed |
| Tool and version used for the assessment |  | missing | `inputs.debris.tool` | mission | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmed |
| Conjunction procedures and action thresholds |  | missing | `organisation.conjunction_procedures` | organisation | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmed |
| Alternative measures for a satellite with little or no manoeuvrability |  | missing | `inputs.debris.alternative_measures` | platform | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmed |
| Space situational awareness service the operator registers with |  | missing | `organisation.ssa.provider` | organisation | D4, D5; confirmed |
| 24/7 contact for conjunction alerts |  | missing | `organisation.contacts.operations_24_7.name` | organisation | D4, D5; confirmed |

## Affidavit

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Signed and notarised financial and operational affidavit, signed within 60 days of filing |  | to write | written or signed by the team | mission | s.5, Affidavit; confirmed |
| Signing officer (chief executive, chief financial officer or equivalent) |  | missing | `organisation.contacts.signing_officer.name` | organisation | s.5, Affidavit; confirmed |

## Coverage, link budgets, spectral efficiency and waivers

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Link budgets |  | missing | `inputs.analysis.link_budget_reference` | mission | s.5.1.9; Annexes A and C; confirmed |
| Waiver requests: parameter, justification, showing of no harmful interference *Which requirements ISED waives for a university CubeSat is not settled.* |  | to write | written or signed by the team | mission | s.5.1.9; Annexes A and C; unknown |

## ITU filing

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| ITU filing sent through ISED (reference and date) *The ITU filing may go in up to six months before this application, and this application must follow within six months of ISED sending the filing.* |  | missing | `inputs.filings.itu_api.reference` | mission | s.5.2; confirmed |

## What stays for the team to write

These items have no data path. The team writes, attaches or signs them.

- Statement of conformity with Radio Regulations Articles 3, 4, 5, 21 and 22, the footnotes, and ITU and SFCG resolutions
- Signed and notarised financial and operational affidavit, signed within 60 days of filing
- Waiver requests: parameter, justification, showing of no harmful interference

## Process rules

- First come, first served.
- No amendment while under review: withdraw and resubmit.
- At most two pending applications per applicant and affiliates.
- One licence and one fee per frequency band.
- Modification requests at least 60 days before launch; annual report by 31 March (conditions of licence N2).

## Fees

Amounts as read on the dates shown. Check the current amount with the authority.

- 136.13 CAD: per MHz of assigned spectrum, per year (2026-2027). Confidence of the record: confirmed.
- 327.13 CAD: minimum per assigned band, per year (2026-2027). Confidence of the record: confirmed.
- 327.13 CAD: developmental licence, flat, per year (2026-2027). Confidence of the record: confirmed.
- 327.13 CAD: amateur radio service, flat, per year (2026-2027). Confidence of the record: confirmed.

## Pending law and policy

None of the following is in force, and none of it is applied in this pack.

- **ISED consultation on a potential Space Act** Published 20 to 22 October 2026; comments due 21 December 2026. Known through law-firm and trade-press summaries; the ISED page and document number were not located. Mission-based licensing; debris, collision avoidance and disposal could move out of spectrum licence conditions; insurance, indemnification and liability limits are among the topics. Described as leaving existing processes in place for now.
- **ISED licensing framework for 2025-2110 MHz and 2200-2290 MHz** Consultation closed 4 November 2026; final framework targeted for spring 2027. Covers launch vehicles and in-orbit servicing in the S-band. Relevant to a mission that uses S-band telemetry, tracking and command.
- **Streamlined small-satellite licensing process** Decision SMSE-009-26 says a streamlined small-satellite process was outside that consultation's scope and may be consulted on later. No procedure in force. Would change the route recommendation.

## Contacts

- Applications: satelliteauthorization-autorisationsatellite@ised-isde.gc.ca
- ITU coordination: satcoord-coordsat@ised-isde.gc.ca
- Debris policy: satelliteplanning-planificationsatellite@ised-isde.gc.ca
