# Export permit screening inputs (Global Affairs Canada)

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** Global Affairs Canada, Export Controls Division
- **Applies** undecided from the data given. When the spacecraft, parts or technology are on the Export Control List and leave Canada. Item 5504 of Group 5 names spacecraft payloads and ground control stations for all destinations other than the United States; item 5400 covers United States-origin goods. The technical thresholds were not retrieved, so classification of a given platform is unknown until Global Affairs Canada or the team's export officer settles it.
- **How it is submitted:** Permit applications go to Global Affairs Canada's online system. No form number is recorded here.
- **Source of the field list:** Export Control List, SOR/89-202, Group 5 items 5400 and 5504; GAC export permit process page (https://www.international.gc.ca/controls-controles/about-a_propos/expor/process-procedures.aspx?lang=eng). Confidence of the record: second hand. GenCube research note 02 section E.3 and note 04 section 5 (15 December 2026). Field groups from note 02 section F.
- **Generated:** 2026-12-15
- **Fields:** filled 2, missing 7, to write 1, not applicable 0

## Exporter

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Exporter identity |  | missing | `organisation.legal_name` | organisation | Research note 02, section F; second hand |
| Export contact |  | missing | `organisation.contacts.export.name` | organisation | Research note 02, section F; second hand |
| Controlled Goods Program registration (if item 5504 goods are handled in Canada) |  | missing | `organisation.export.controlled_goods_registration` | organisation | Research note 02, section F; second hand |

## Items

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Selected parts whose record carries an export-control flag | none | filled |  | platform | Research note 02, section F; second hand |
| Selected parts with unknown export-control status | eps: isispace.iceps2-ieps-compact-eps; obc: acubesat.obc-adcs.v2-5; mtq: isispace.imtq-v2; radio: libre-space.satnogs-comms.v0-3; sun: solarmems.nanossoc-d60; antenna: isispace.ants-deployable-antenna-system; tray: gencube.mech.unit-tray | filled |  | platform | Research note 02, section F; second hand |
| Export Control List classification per item, and United States-origin content |  | to write | written or signed by the team | platform | Research note 02, section F; second hand |

## Destination and end use

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Destination country (launch site or integrator) |  | missing | `inputs.export.destination_country` | mission | Research note 02, section F; second hand |
| Consignee |  | missing | `inputs.export.consignee` | mission | Research note 02, section F; second hand |
| End-use statement |  | missing | `inputs.export.end_use` | mission | Research note 02, section F; second hand |
| Shipping date |  | missing | `inputs.export.shipping_date` | mission | Research note 02, section F; second hand |

## What stays for the team to write

These items have no data path. The team writes, attaches or signs them.

- Export Control List classification per item, and United States-origin content
