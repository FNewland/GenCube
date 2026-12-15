# Regulatory pack for GenCube worked example: 3U teaching mission

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

This pack holds one draft per filing, filled from the mission file, the organisation profile and the regulatory inputs. The field values are in the values folder as YAML. Nothing has been sent to any authority.

**No organisation profile was found (mission key organisation: -). Every field that comes from the profile is listed as missing.**

## Order of the filings

| # | Filing | Applies | filled | missing | to write | not applicable |
|---|---|---|---|---|---|---|
| 1 | [Debris mitigation assessment against Decision SMSE-009-26 (input to the ISED application)](01-debris-assessment.md) | yes. | 7 | 11 | 0 | 0 |
| 2 | [ITU filing inputs: advance publication and notification (sent by ISED)](02-itu-filing.md) | yes. | 13 | 24 | 0 | 10 |
| 3 | [Space station spectrum licence application (ISED, CPC-2-6-02)](03-ised-space-station.md) | yes. | 13 | 42 | 3 | 1 |
| 4 | [Earth station spectrum licence and site approval (ISED, CPC-2-6-01)](04-ised-earth-station.md) | undecided from the data given. | 7 | 39 | 2 | 0 |
| 5 | [IARU amateur satellite frequency coordination request](05-iaru-coordination.md) | undecided from the data given. | 11 | 26 | 3 | 0 |
| 6 | [Remote sensing space system operating licence application (RSSSA, Global Affairs Canada)](06-rsssa-licence.md) | yes. | 10 | 45 | 7 | 0 |
| 7 | [Export permit screening inputs (Global Affairs Canada)](07-export-permit.md) | undecided from the data given. | 2 | 7 | 1 | 0 |
| 8 | [Licence-evidence letter for the launch provider](08-launch-licence-evidence.md) | yes. | 2 | 13 | 1 | 0 |
| 9 | [Space object registration (Canadian Space Agency, for the United Nations Register)](09-space-object-registration.md) | yes. | 6 | 6 | 1 | 0 |

The order follows the dependencies: the debris assessment and the ITU filing feed the ISED application; the IARU request quotes the ITU filing; the remote sensing application quotes the ISED licence and the ITU registration; the launch provider asks for evidence of all of them; registration follows launch.

## Licensing route

Recommended route: Developmental licence. ISED licence category to request: developmental. ISED decides.

**Open point.** ISED's treatment of a university CubeSat is not settled. The published procedure has no small-satellite track, and how ISED applies the rule that developmental licences are not available for telemetry, tracking and command spectrum to a CubeSat whose only links are of that kind is unknown. One public example (VIOLET, University of New Brunswick) lists a licence described as developmental/amateur radio while stating that the satellite is not an amateur radio satellite. Ask ISED before committing to a route.

See route.md.

## Filing timeline

Every step can still start on time according to the published standards.

See timeline.md.

## Debris mitigation check against Decision SMSE-009-26

Overall: cannot be checked

See debris-check.md.

## Paths to complete

- `inputs.platform.mass_kg`
- `inputs.platform.area_to_mass_m2_per_kg`
- `inputs.debris.disposal_reliability`
- `inputs.debris.collision_probability_large`
- `inputs.debris.collision_probability_small`
- `inputs.debris.objects_within_30km`
- `inputs.debris.tool`
- `organisation.conjunction_procedures`
- `inputs.debris.alternative_measures`
- `organisation.ssa.provider`
- `organisation.contacts.operations_24_7.name`
- `organisation.licensee.itu_operating_agency`
- `organisation.licensee.itu_esubmission_id`
- `inputs.schedule.entry_into_service`
- `mission.orbit.inclination_deg`
- `inputs.links.ttc.beam`
- `inputs.links.data-down.beam`
- `inputs.links.ttc.antenna_gain_dbi`
- `inputs.links.data-down.antenna_gain_dbi`
- `inputs.links.ttc.antenna_pattern`
- `inputs.links.data-down.antenna_pattern`
- `inputs.links.ttc.api_range_mhz`
- `inputs.links.data-down.api_range_mhz`
- `mission.radio_plan[ttc].frequency_mhz`
- `mission.radio_plan[data-down].frequency_mhz`
- `inputs.links.ttc.class_of_station`
- `inputs.links.data-down.class_of_station`
- `inputs.links.ttc.nature_of_service`
- `inputs.links.data-down.nature_of_service`
- `inputs.links.ttc.polarisation`
- `inputs.links.data-down.polarisation`
- `inputs.links.ttc.tx_power_w`
- `inputs.links.data-down.tx_power_w`
- `inputs.links.ttc.power_density_dbw_hz`
- `inputs.links.data-down.power_density_dbw_hz`
- `inputs.platform.service_area`
- `organisation.earth_stations.name`
- `organisation.earth_stations.country`
- `organisation.earth_stations.latitude_deg`
- `organisation.earth_stations.longitude_deg`
- `organisation.earth_stations.antenna.tx_gain_dbi`
- `organisation.earth_stations.antenna.pattern`
- `organisation.earth_stations.radio.noise_temperature_k`
- `organisation.legal_name`
- `organisation.address`
- `organisation.contacts.regulatory.name`
- `organisation.contacts.regulatory.email`
- `organisation.contacts.regulatory.phone`
- `mission.radio_plan[ttc].service`
- `mission.radio_plan[data-down].service`
- `inputs.platform.capacity_statement`
- `organisation.eligibility_statement`
- `organisation.incorporation.name`
- `organisation.incorporation.date`
- `organisation.incorporation.jurisdiction`
- `organisation.incorporation.number`
- `organisation.control_centre.address`
- `organisation.control_centre.country`
- `organisation.control_centre.canadian_staff_statement`
- `organisation.control_centre.third_party_agreement`
- `inputs.platform.description`
- `mission.ground_stations.name`
- `inputs.platform.coverage_statement`
- `inputs.orbit.raan_deg`
- `inputs.orbit.initial_phase_deg`
- `inputs.orbit.argument_of_perigee_deg`
- `inputs.debris.avoidance_method`
- `organisation.contacts.signing_officer.name`
- `inputs.analysis.link_budget_reference`
- `inputs.filings.itu_api.reference`
- `inputs.schedule.earth_station_start`
- `inputs.schedule.earth_station_term`
- `organisation.earth_stations.municipality`
- `organisation.earth_stations.address`
- `organisation.earth_stations.itu_class_of_station`
- `organisation.earth_stations.ground_elevation_m`
- `organisation.earth_stations.operating_radius_km`
- `organisation.earth_stations.antenna.centre_height_m`
- `organisation.earth_stations.antenna.azimuth_range_deg`
- `organisation.earth_stations.antenna.elevation_range_deg`
- `organisation.earth_stations.antenna.diameter_m`
- `organisation.earth_stations.antenna.rx_gain_dbi`
- `organisation.earth_stations.antenna.beamwidth_deg`
- `organisation.earth_stations.radio.tx_power_w`
- `organisation.earth_stations.radio.power_density_dbw_hz`
- `organisation.earth_stations.radio.c_n_db`
- `organisation.earth_stations.nature_of_service`
- `organisation.earth_stations.attestations.srsp_101`
- `organisation.earth_stations.attestations.srsp_102`
- `organisation.earth_stations.attestations.safety_code_6`
- `organisation.earth_stations.attestations.cpc_2_0_03_land_use`
- `organisation.earth_stations.attestations.engineer_certification`
- `organisation.earth_stations.attestations.emc_study`
- `organisation.earth_stations.attestations.impact_assessment`
- `organisation.earth_stations.attestations.transport_canada_nav_canada`
- `organisation.amateur.licensee_name`
- `organisation.amateur.call_sign`
- `organisation.amateur.email`
- `organisation.amateur.national_society`
- `organisation.amateur.amsat_organisation`
- `inputs.purpose.amateur_component`
- `inputs.links.ttc.tuning_range`
- `inputs.links.data-down.tuning_range`
- `inputs.links.ttc.eirp_dbw`
- `inputs.links.data-down.eirp_dbw`
- `inputs.links.ttc.noise_temperature_k`
- `inputs.links.data-down.noise_temperature_k`
- `inputs.analysis.power_budget_reference`
- `inputs.platform.command_cipher`
- `inputs.platform.transmitter_shutoff`
- `organisation.earth_stations.call_sign`
- `inputs.purpose.formats_published_url`
- `organisation.contacts.rsssa.name`
- `organisation.ownership.directors`
- `organisation.ownership.operations_officers`
- `organisation.ownership.owners_10_percent`
- `organisation.ownership.secured_creditors`
- `organisation.ownership.creditors_over_5_percent`
- `organisation.records_address`
- `inputs.data_policy.communication_plan`
- `inputs.launch.vehicle`
- `inputs.launch.site`
- `inputs.orbit.tolerances`
- `inputs.orbit.repeat_cycle`
- `inputs.debris.mitigation_strategy`
- `inputs.debris.casualty_probability`
- `inputs.debris.surviving_debris`
- `inputs.platform.hazardous_materials`
- `inputs.debris.disposal_orbit`
- `inputs.debris.operational_debris`
- `inputs.platform.drawing_reference`
- `inputs.platform.data_handling`
- `inputs.platform.attitude_control`
- `inputs.platform.propulsion_description`
- `inputs.payload_sensor.modes`
- `inputs.payload_sensor.resolution_m`
- `inputs.payload_sensor.spectral_bands`
- `inputs.payload_sensor.field_of_view_deg`
- `inputs.payload_sensor.geolocation_accuracy`
- `inputs.data_policy.minimum_delivery_time`
- `organisation.security.command_protection_plan_reference`
- `organisation.security.data_protection_plan_reference`
- `organisation.security.combined_plan`
- `organisation.ownership.affiliated_entities`
- `inputs.data_policy.system_participants`
- `inputs.filings.ised_space_station.reference`
- `organisation.contacts.export.name`
- `organisation.export.controlled_goods_registration`
- `inputs.export.destination_country`
- `inputs.export.consignee`
- `inputs.export.end_use`
- `inputs.export.shipping_date`
- `mission.launch.provider`
- `inputs.filings.ised_space_station.status`
- `inputs.filings.iaru_coordination.reference`
- `inputs.filings.rsssa_licence.reference`
- `inputs.filings.ised_earth_station.reference`
- `organisation.ssa.registration_reference`
- `inputs.debris.report_reference`
- `inputs.launch.launching_states`
- `inputs.launch.international_designator`

## Pending law and policy

None of the following is in force, and none of it is applied in this pack.

- **Bill C-28, Canadian Space Launch Act** First reading 21 April 2026; second reading passed 26 November 2026; referred to the Standing Committee on Transport, Infrastructure and Communities. No later stage recorded.
- **ISED consultation on a potential Space Act** Published 20 to 22 October 2026; comments due 21 December 2026. Known through law-firm and trade-press summaries; the ISED page and document number were not located.
- **ISED licensing framework for 2025-2110 MHz and 2200-2290 MHz** Consultation closed 4 November 2026; final framework targeted for spring 2027.
- **Review of the Remote Sensing Space Systems Regulations** Global Affairs Canada lists the Regulations as under review, intended result amendment, timing 'medium term' (page modified 29 May 2025). Next statutory review due in 2027. No amendment made as of the dates read.
- **Streamlined small-satellite licensing process** Decision SMSE-009-26 says a streamlined small-satellite process was outside that consultation's scope and may be consulted on later. No procedure in force.
