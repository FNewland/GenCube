# Licence-evidence letter for the launch provider

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** Launch provider or rideshare aggregator (not a regulator)
- **Applies** yes. Launch providers ask for evidence of the radio licence, the ITU filing, IARU coordination where amateur bands are used, and the remote sensing licence where an imager is carried. The provider's own template governs.
- **How it is submitted:** Signed per launch and sent to the provider with copies of the on-orbit licences. Recorded due dates: SpaceX rideshare, two months before launch and before shipment; Nanoracks (ISS), licences in place 3.5 months before launch; CubeSat 101 advises applying within about 30 days of manifest.
- **Source of the field list:** SpaceX Rideshare Payload User's Guide, Appendix F (payload licensing certification letter) and Appendix G, Table G-3; CubeSat Design Specification 2.4.1. Confidence of the record: second hand. GenCube research note 03 (15 December 2026): deliverables table and the generic/mission table. The wording of the Appendix F template was not recorded; the fields below are the evidence items the note lists.
- **Generated:** 2026-12-15
- **Fields:** filled 2, missing 13, to write 1, not applicable 0

## Parties

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Satellite operator |  | missing | `organisation.legal_name` | organisation | Research note 03, deliverables; second hand |
| Signing officer |  | missing | `organisation.contacts.signing_officer.name` | organisation | Research note 03, deliverables; second hand |
| Satellite name | GenCube worked example: 3U teaching mission | filled |  | mission | Research note 03, deliverables; second hand |
| Launch provider or aggregator |  | missing | `mission.launch.provider` | mission | Research note 03, deliverables; second hand |
| Planned launch date | 2029-06-15 | filled |  | mission | Research note 03, deliverables; second hand |

## Licence evidence

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| National radio licence for the satellite (ISED): reference and date |  | missing | `inputs.filings.ised_space_station.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| Status of the ISED licence |  | missing | `inputs.filings.ised_space_station.status` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| ITU filing: reference and status |  | missing | `inputs.filings.itu_api.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| IARU coordination letter: reference and date |  | missing (may not apply) | `inputs.filings.iaru_coordination.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| Remote sensing licence: reference and date |  | missing | `inputs.filings.rsssa_licence.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| Earth station licence: reference |  | missing (may not apply) | `inputs.filings.ised_earth_station.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| Transmit frequencies (MHz), per link | ttc: (blank); data-down: (blank) | missing | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| Transmitter survey: power (W), per link | ttc: (blank); data-down: (blank) | missing | `inputs.links.ttc.tx_power_w`, `inputs.links.data-down.tx_power_w` | platform | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| Space situational awareness registration |  | missing | `organisation.ssa.registration_reference` | organisation | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |
| Debris assessment reference |  | missing | `inputs.debris.report_reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; second hand |

## Signature

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Signature and date, per launch |  | to write | written or signed by the team | mission | SpaceX Appendix F; second hand |

## What stays for the team to write

These items have no data path. The team writes, attaches or signs them.

- Signature and date, per launch
