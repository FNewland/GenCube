# Licence de spectre de station terrienne et approbation de site (ISDE, CPC-2-6-01)

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Innovation, Sciences et Développement économique Canada (ISDE)
- **S'applique** indéterminé d'après les données fournies. Une demande pour chaque station canadienne assurant la télémesure, la télécommande ou le contrôle, y compris dans les bandes d'amateur. Une station à l'étranger est autorisée par le pays hôte.
- **Mode de dépôt :** Déposée en ligne dans le Système de gestion du spectre d'ISDE, au plus tôt deux ans avant la date de mise en service. Les licences expirent le 31 mars et se renouvellent pour 12 mois.
- **Source de la liste des champs :** CPC-2-6-01, Spectrum licences and site approvals for earth stations requiring site approval, Issue 6, September 2023 (https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/289). Confiance de la fiche : confirmé. Field list taken from GenCube research note 02 (15 December 2026), section A.5 (Annex A of the CPC).
- **Produit le :** 2026-12-15
- **Champs :** rempli 7, manquant 39, à rédiger 2, sans objet 0

## Licence

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Demandeur (dénomination sociale) |  | manquant | `organisation.legal_name` | organisation | Annex A, Licence; confirmé |
| Personne-ressource |  | manquant | `organisation.contacts.regulatory.name` | organisation | Annex A, Licence; confirmé |
| Courriel de la personne-ressource |  | manquant | `organisation.contacts.regulatory.email` | organisation | Annex A, Licence; confirmé |
| Certificat de constitution |  | manquant | `organisation.incorporation.number` | organisation | Annex A, Licence; confirmé |
| Confirmation, par l'exploitant du satellite, d'une entente de communication |  | à rédiger | rédigé ou signé par l'équipe | mission | Annex A, Licence; confirmé |
| Licence de développement ou non | oui | rempli |  | mission | Annex A, Licence; confirmé |
| Date de début |  | manquant | `inputs.schedule.earth_station_start` | mission | Annex A, Licence; confirmé |
| Durée demandée |  | manquant | `inputs.schedule.earth_station_term` | mission | Annex A, Licence; confirmé |
| Nom du satellite ou de la constellation | GenCube worked example: 3U teaching mission | rempli |  | mission | Annex A, Licence; confirmé |
| Limite inférieure de fréquence de chaque liaison (MHz) | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Annex A, Licence; confirmé |
| Limite supérieure de fréquence de chaque liaison (MHz) | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Annex A, Licence; confirmé |

## Site

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Nom de la station |  | manquant | `organisation.earth_stations.name` | plateforme | Annex A, Site; confirmé |
| Municipalité |  | manquant | `organisation.earth_stations.municipality` | plateforme | Annex A, Site; confirmé |
| Adresse ou nom du site |  | manquant | `organisation.earth_stations.address` | plateforme | Annex A, Site; confirmé |
| Classe de station UIT |  | manquant | `organisation.earth_stations.itu_class_of_station` | plateforme | Annex A, Site; confirmé |
| Latitude, WGS84, à 0,1 seconde près |  | manquant | `organisation.earth_stations.latitude_deg` | plateforme | Annex A, Site; confirmé |
| Longitude, WGS84, à 0,1 seconde près |  | manquant | `organisation.earth_stations.longitude_deg` | plateforme | Annex A, Site; confirmé |
| Altitude du sol (m) |  | manquant | `organisation.earth_stations.ground_elevation_m` | plateforme | Annex A, Site; confirmé |
| Rayon d'exploitation, pour une station transportable (km) |  | manquant (peut ne pas s'appliquer) | `organisation.earth_stations.operating_radius_km` | plateforme | Annex A, Site; confirmé |
| Station spatiale associée | GenCube worked example: 3U teaching mission | rempli |  | mission | Annex A, Site; confirmé |

## Antenne

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Hauteur du centre de l'antenne (m) |  | manquant | `organisation.earth_stations.antenna.centre_height_m` | plateforme | Annex A, Antenna; confirmé |
| Plage d'azimut (degrés) |  | manquant | `organisation.earth_stations.antenna.azimuth_range_deg` | plateforme | Annex A, Antenna; confirmé |
| Plage d'élévation (degrés) ; limites supérieures pour un système non géostationnaire |  | manquant | `organisation.earth_stations.antenna.elevation_range_deg` | plateforme | Annex A, Antenna; confirmé |
| Diamètre de l'antenne (m) |  | manquant | `organisation.earth_stations.antenna.diameter_m` | plateforme | Annex A, Antenna; confirmé |
| Gain d'émission (dBi) |  | manquant | `organisation.earth_stations.antenna.tx_gain_dbi` | plateforme | Annex A, Antenna; confirmé |
| Gain de réception (dBi) |  | manquant | `organisation.earth_stations.antenna.rx_gain_dbi` | plateforme | Annex A, Antenna; confirmé |
| Ouverture du faisceau à mi-puissance (degrés) |  | manquant | `organisation.earth_stations.antenna.beamwidth_deg` | plateforme | Annex A, Antenna; confirmé |
| Diagramme de référence UIT ou diagramme mesuré |  | manquant | `organisation.earth_stations.antenna.pattern` | plateforme | Annex A, Antenna; confirmé |

## Émetteur et récepteur

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Fréquence porteuse de chaque liaison (MHz) | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Annex A, Transmitter/receiver; confirmé |
| Polarisation de chaque liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.polarisation`, `inputs.links.data-down.polarisation` | plateforme | Annex A, Transmitter/receiver; confirmé |
| Largeur de bande occupée de chaque liaison (kHz) | ttc: 15.36; data-down: 2000 | rempli |  | plateforme | Annex A, Transmitter/receiver; confirmé |
| Désignation d'émission de chaque liaison | ttc: 15K4F1D; data-down: 2M00G1D | rempli |  | plateforme | Annex A, Transmitter/receiver; confirmé |
| Modulation de chaque liaison | ttc: GMSK; data-down: QPSK | rempli |  | plateforme | Annex A, Transmitter/receiver; confirmé |
| Débit binaire de chaque liaison (bit/s) | ttc: 9600; data-down: 1e+06 | rempli |  | plateforme | Annex A, Transmitter/receiver; confirmé |
| Puissance de l'émetteur de la station (W) |  | manquant | `organisation.earth_stations.radio.tx_power_w` | plateforme | Annex A, Transmitter/receiver; confirmé |
| Limite de densité de puissance de la station |  | manquant | `organisation.earth_stations.radio.power_density_dbw_hz` | plateforme | Annex A, Transmitter/receiver; confirmé |
| Température de bruit du système de réception (K) |  | manquant | `organisation.earth_stations.radio.noise_temperature_k` | plateforme | Annex A, Transmitter/receiver; confirmé |
| Rapport porteuse sur bruit (dB) |  | manquant | `organisation.earth_stations.radio.c_n_db` | plateforme | Annex A, Transmitter/receiver; confirmé |

## Coordination

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Nature du service |  | manquant | `organisation.earth_stations.nature_of_service` | plateforme | Annex A, Coordination; confirmé |
| Diagrammes de la zone de coordination, s'ils existent |  | à rédiger | rédigé ou signé par l'équipe | plateforme | Annex A, Coordination; confirmé |

## Attestations

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Attestation : PNRH-101 |  | manquant | `organisation.earth_stations.attestations.srsp_101` | plateforme | Annex A, Attestations; confirmé |
| Attestation : PNRH-102 |  | manquant | `organisation.earth_stations.attestations.srsp_102` | plateforme | Annex A, Attestations; confirmé |
| Attestation : Code de sécurité 6 (exposition aux radiofréquences) |  | manquant | `organisation.earth_stations.attestations.safety_code_6` | plateforme | Annex A, Attestations; confirmé |
| Attestation : consultation sur l'utilisation du sol selon la CPC-2-0-03, avec l'approbation d'utilisation du sol avant l'approbation du site |  | manquant | `organisation.earth_stations.attestations.cpc_2_0_03_land_use` | plateforme | Annex A, Attestations; confirmé |
| Données techniques certifiées par un ingénieur titulaire d'un permis provincial |  | manquant | `organisation.earth_stations.attestations.engineer_certification` | plateforme | Annex A, Attestations; confirmé |
| Étude de compatibilité électromagnétique |  | manquant | `organisation.earth_stations.attestations.emc_study` | plateforme | Annex A, Attestations; confirmé |
| Attestation : Loi sur l'évaluation d'impact |  | manquant | `organisation.earth_stations.attestations.impact_assessment` | plateforme | Annex A, Attestations; confirmé |
| Attestation : Transports Canada et NAV CANADA |  | manquant | `organisation.earth_stations.attestations.transport_canada_nav_canada` | plateforme | Annex A, Attestations; confirmé |

## Ce qu'il reste à rédiger par l'équipe

Ces éléments n'ont pas de chemin de données. L'équipe les rédige, les joint ou les signe.

- Confirmation, par l'exploitant du satellite, d'une entente de communication
- Diagrammes de la zone de coordination, s'ils existent

## Droits

Montants lus aux dates indiquées. Vérifier le montant en vigueur auprès de l'autorité.

- 2,180.83 CAD: station terrienne à site approuvé, 1 GHz ou moins, par MHz, par an (2026-2027). Confiance de la fiche : confirmé.
- 109.04 CAD: de plus de 1 GHz à 3,4 GHz, par MHz, par an (2026-2027). Confiance de la fiche : confirmé.
- 21.80 CAD: de plus de 3,4 GHz à 7,075 GHz, par MHz, par an (2026-2027). Confiance de la fiche : confirmé.
- 10.90 CAD: de plus de 7,075 GHz à 17,3 GHz, par MHz, par an (2026-2027). Confiance de la fiche : confirmé.
- 174.47 CAD: minimum, développement ou service de radioamateur, forfait, par bande, par an ; aucun droit supplémentaire pour l'approbation du site (2026-2027). Confiance de la fiche : confirmé.

## Lois et politiques en attente

Aucun des éléments suivants n'est en vigueur, et aucun n'est appliqué dans ce dossier.

- **Cadre de délivrance de licences d'ISDE pour 2025-2110 MHz et 2200-2290 MHz** Consultation close le 4 novembre 2026 ; cadre définitif visé pour le printemps 2027. Vise les lanceurs et l'entretien en orbite dans la bande S. Pertinent pour une mission utilisant la bande S pour la télémesure, la poursuite et la télécommande.
