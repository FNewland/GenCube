# Dossier réglementaire de GenCube worked example: 3U teaching mission

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

Ce dossier contient une ébauche par dépôt, remplie à partir du fichier de mission, du profil de l'organisation et des données réglementaires. Les valeurs des champs se trouvent en YAML dans le dossier values. Rien n'a été envoyé à une autorité.

**Aucun profil d'organisation n'a été trouvé (clé organisation de la mission : -). Tous les champs tirés du profil sont indiqués comme manquants.**

## Ordre des dépôts

| # | Dépôt | S'applique | rempli | manquant | à rédiger | sans objet |
|---|---|---|---|---|---|---|
| 1 | [Évaluation de la réduction des débris au regard de la décision SMSE-009-26 (intrant de la demande à ISDE)](01-debris-assessment.md) | oui. | 7 | 11 | 0 | 0 |
| 2 | [Données du dépôt UIT : publication anticipée et notification (transmises par ISDE)](02-itu-filing.md) | oui. | 13 | 24 | 0 | 10 |
| 3 | [Demande de licence de spectre de station spatiale (ISDE, CPC-2-6-02)](03-ised-space-station.md) | oui. | 13 | 42 | 3 | 1 |
| 4 | [Licence de spectre de station terrienne et approbation de site (ISDE, CPC-2-6-01)](04-ised-earth-station.md) | indéterminé d'après les données fournies. | 7 | 39 | 2 | 0 |
| 5 | [Demande de coordination de fréquences de satellite d'amateur auprès de l'IARU](05-iaru-coordination.md) | indéterminé d'après les données fournies. | 11 | 26 | 3 | 0 |
| 6 | [Demande de licence d'exploitation de système de télédétection spatiale (LSTS, Affaires mondiales Canada)](06-rsssa-licence.md) | oui. | 10 | 45 | 7 | 0 |
| 7 | [Éléments d'examen pour une licence d'exportation (Affaires mondiales Canada)](07-export-permit.md) | indéterminé d'après les données fournies. | 2 | 7 | 1 | 0 |
| 8 | [Lettre d'attestation des licences pour le fournisseur de lancement](08-launch-licence-evidence.md) | oui. | 2 | 13 | 1 | 0 |
| 9 | [Immatriculation de l'objet spatial (Agence spatiale canadienne, pour le registre des Nations Unies)](09-space-object-registration.md) | oui. | 6 | 6 | 1 | 0 |

L'ordre suit les dépendances : l'évaluation des débris et le dépôt UIT alimentent la demande à ISDE ; la demande à l'IARU cite le dépôt UIT ; la demande de télédétection cite la licence d'ISDE et l'enregistrement UIT ; le fournisseur de lancement demande la preuve de l'ensemble ; l'immatriculation suit le lancement.

## Filière de licence

Filière recommandée : Licence de développement. Catégorie de licence à demander à ISDE : développement. ISDE décide.

**Point ouvert.** Le traitement par ISDE d'un CubeSat universitaire n'est pas établi. La procédure publiée ne prévoit aucune voie pour les petits satellites, et l'on ignore comment ISDE applique à un CubeSat dont toutes les liaisons sont de télémesure, de poursuite et de télécommande la règle selon laquelle les licences de développement ne sont pas offertes pour ce spectre. Un exemple public (VIOLET, Université du Nouveau-Brunswick) mentionne une licence décrite comme de développement/radioamateur tout en précisant que le satellite n'est pas un satellite de radioamateur. Consulter ISDE avant de s'engager dans une filière.

Voir route.md.

## Calendrier des dépôts

Chaque étape peut encore commencer à temps selon les normes publiées.

Voir timeline.md.

## Vérification de la réduction des débris au regard de la décision SMSE-009-26

Résultat d'ensemble : ne peut pas être vérifiée

Voir debris-check.md.

## Chemins à compléter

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

## Lois et politiques en attente

Aucun des éléments suivants n'est en vigueur, et aucun n'est appliqué dans ce dossier.

- **Projet de loi C-28, Loi canadienne sur les lancements spatiaux** Première lecture le 21 avril 2026 ; deuxième lecture adoptée le 26 novembre 2026 ; renvoi au Comité permanent des transports, de l'infrastructure et des collectivités. Aucune étape ultérieure consignée.
- **Consultation d'ISDE sur une éventuelle loi sur l'espace** Publiée du 20 au 22 octobre 2026 ; observations attendues au plus tard le 21 décembre 2026. Connue par des résumés de cabinets d'avocats et de la presse spécialisée ; la page d'ISDE et le numéro du document n'ont pas été trouvés.
- **Cadre de délivrance de licences d'ISDE pour 2025-2110 MHz et 2200-2290 MHz** Consultation close le 4 novembre 2026 ; cadre définitif visé pour le printemps 2027.
- **Examen du Règlement sur les systèmes de télédétection spatiale** Affaires mondiales Canada indique que le Règlement est en cours d'examen, résultat visé : modification, échéance « moyen terme » (page modifiée le 29 mai 2025). Prochain examen prévu par la loi en 2027. Aucune modification apportée aux dates consultées.
- **Processus simplifié de délivrance de licences pour les petits satellites** La décision SMSE-009-26 indique qu'un processus simplifié pour les petits satellites sortait du cadre de cette consultation et pourrait faire l'objet d'une consultation ultérieure. Aucune procédure en vigueur.
