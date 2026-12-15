# Debris mitigation assessment against Decision SMSE-009-26 (input to the ISED application)

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

- **Mission:** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Authority:** Innovation, Science and Economic Development Canada (ISED)
- **Applies** yes. The application requirements took effect when the decision was published. The updated licence conditions apply to satellites launched two years or more after publication, so from about April 2028 (D18, D19).
- **How it is submitted:** Attached to the space station licence application as its debris mitigation plan. The numbers come from the design analysis; GenCube checks them against each rule and does not compute them here.
- **Source of the field list:** Decision on debris mitigation licensing requirements and conditions, SMSE-009-26, April 2026 (https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486). Confidence of the record: confirmed. Rules taken from GenCube research note 02 (15 December 2026), section A.3.
- **Generated:** 2026-12-15
- **Fields:** filled 7, missing 11, to write 0, not applicable 0

## Values taken from the design analysis

| Field | Value | Status | Where to complete | Scope | Clause and confidence |
|---|---|---|---|---|---|
| Smallest dimension, deployables excluded (cm) | 10 | filled |  | platform | D9; confirmed |
| Apogee altitude (km) | 450 | filled |  | mission | D15; confirmed |
| Mass (kg) |  | missing | `inputs.platform.mass_kg` | mission | D3; confirmed |
| Area-to-mass ratio (m2/kg) |  | missing | `inputs.platform.area_to_mass_m2_per_kg` | mission | D3; confirmed |
| Active propulsion fitted | no | filled |  | platform | D15; confirmed |
| Orbital lifetime from deployment (years) | 3.99 | filled |  | mission | D10; confirmed |
| Time in orbit after end of operational life (years) | 3.49 | filled |  | mission | D10; confirmed |
| Basis of the lifetime figures (computed by the analysis, or declared) | Computed: orbital lifetime 3.99 years from gencube.analysis (solar activity case low, the longest), less an operational life of 0.5 years. | filled |  | mission | D10; confirmed |
| Disposal method | Natural decay from 450 km; no propulsion and no disposal device. | filled |  | platform | D10; confirmed |
| Probability of successful disposal |  | missing | `inputs.debris.disposal_reliability` | platform | D11; confirmed |
| Collision probability, objects larger than 10 cm |  | missing | `inputs.debris.collision_probability_large` | mission | D6; confirmed |
| Collision probability, smaller debris |  | missing | `inputs.debris.collision_probability_small` | mission | D7; confirmed |
| Planned and operating satellites within 30 km of the orbit |  | missing | `inputs.debris.objects_within_30km` | mission | D1; confirmed |
| Tool and version used |  | missing | `inputs.debris.tool` | mission | D1, D7; confirmed |
| Conjunction procedures and thresholds |  | missing | `organisation.conjunction_procedures` | organisation | D8; confirmed |
| Alternative measures without propulsion |  | missing | `inputs.debris.alternative_measures` | platform | D8; confirmed |
| Space situational awareness service |  | missing | `organisation.ssa.provider` | organisation | D4, D5; confirmed |
| 24/7 contact |  | missing | `organisation.contacts.operations_24_7.name` | organisation | D4, D5; confirmed |

## Rules of the decision

The check of each rule is in debris-check.md.

## Open points

- The conditions of licence (N2) were summarised in the research as requiring 'controlled re-entry' within five years, while the decision speaks of de-orbiting. A CubeSat re-enters uncontrolled. Read the N2 wording before stating the requirement.
- No casualty-risk threshold and no passivation rule were found in the decision text retrieved. The RSSSA Regulations ask for loss-of-life probability and surviving debris.

## Pending law and policy

None of the following is in force, and none of it is applied in this pack.

- **ISED consultation on a potential Space Act** Published 20 to 22 October 2026; comments due 21 December 2026. Known through law-firm and trade-press summaries; the ISED page and document number were not located. Mission-based licensing; debris, collision avoidance and disposal could move out of spectrum licence conditions; insurance, indemnification and liability limits are among the topics. Described as leaving existing processes in place for now.
