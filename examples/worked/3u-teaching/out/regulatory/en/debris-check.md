# Debris mitigation check against Decision SMSE-009-26

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

Each rule of the decision is compared with the values supplied by the design analysis. GenCube does not compute lifetime, reliability or collision probability here.

**Overall:** cannot be checked

| Rule | Requirement | Value | Result |
|---|---|---|---|
| D9 | A LEO satellite is at least 10 cm in its smallest dimension, deployables excluded. | 10.0 | met. The value sits exactly on the limit. |
| D10 | A LEO satellite de-orbits as soon as practicable and no later than five years after the end of its operational life. | 3.49 | met. Computed: orbital lifetime 3.99 years from gencube.analysis (solar activity case low, the longest), less an operational life of 0.5 years. |
| D11 | Probability of successful disposal of at least 90% per satellite; 99% is encouraged. |  | cannot be checked. Complete `inputs.debris.disposal_reliability`. |
| D13 | MEO and HEO satellites keep the 25-year rule for now. |  | not applicable |
| D15 | A non-geostationary satellite with apogee above 600 km has active propulsion for avoidance and de-orbit. | 450.0 | not applicable. Apogee at or below 600.0 km. |
| D16 | Redundant propulsion is not required. |  | for information |
| D14 | A satellite deployed above crewed-mission altitudes shows an avoidance-manoeuvre capability, by any technology. |  | cannot be checked. Complete `inputs.debris.avoidance_capability`. |
| D1 | Orbital environment assessment: count planned and operating satellites within 30 km of the proposed orbit, identify collision risks and coordination measures, and name the tool used. A rideshare assesses the expected orbit and updates it if the final orbit differs. |  | cannot be checked. Complete `inputs.debris.objects_within_30km`, `inputs.debris.tool`. |
| D6 | Collision probability per satellite below 0.001 for objects larger than 10 cm. |  | cannot be checked. Complete `inputs.debris.collision_probability_large`. |
| D7 | Collision probability per satellite below 0.01 for smaller debris; assumptions and tools documented. NASA DAS is accepted. |  | cannot be checked. Complete `inputs.debris.collision_probability_small`. |
| D8 | Describe conjunction procedures and action thresholds for operational and de-orbit life; a satellite without propulsion describes alternative measures. |  | cannot be checked. Complete `organisation.conjunction_procedures`, `inputs.debris.alternative_measures`. |
| D4-D5 | Condition of licence: register with a space situational awareness service and maintain it; keep ephemerides and contacts current; respond to conjunction alerts; name a 24/7 contact. ISED names no provider. |  | cannot be checked. Complete `organisation.ssa.provider`, `organisation.contacts.operations_24_7.name`. |
| D3 | An updated plan is needed when the area-to-mass ratio, an orbit beyond ITU tolerances, or operational behaviour changes the risk. |  | for information |
| D18-D19 | Application requirements took effect on publication. Updated debris conditions apply only to satellites launched two years or more after publication (about April 2028). | 2029-06-15 | for information. The launch date falls in the period in which the updated conditions apply. |
| D20 | Case-by-case waivers under CPC-2-6-02 s.5.1.9; projects already under way may ask. |  | for information |

## Open points

- The conditions of licence (N2) were summarised in the research as requiring 'controlled re-entry' within five years, while the decision speaks of de-orbiting. A CubeSat re-enters uncontrolled. Read the N2 wording before stating the requirement.
- No casualty-risk threshold and no passivation rule were found in the decision text retrieved. The RSSSA Regulations ask for loss-of-life probability and surviving debris.
