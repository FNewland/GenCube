# Demande de coordination de fréquences de satellite d'amateur auprès de l'IARU

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Union internationale des radioamateurs (IARU), groupe de coordination des fréquences de satellite. L'IARU n'est pas une autorité de réglementation : l'administration nationale autorise la station.
- **S'applique** indéterminé d'après les données fournies. Uniquement lorsque la mission utilise des bandes du service d'amateur par satellite.
- **Mode de dépôt :** Le formulaire de demande (version 40, en vigueur depuis le 15 mai 2020 ; les versions antérieures sont refusées) est envoyé à satcoord@iaru.org. Ce document énumère les valeurs à reporter dans ce formulaire. L'envoyer tôt, idéalement juste après la revue de conception préliminaire.
- **Source de la liste des champs :** IARU Amateur Satellite Coordination Request, instructions, Form version 40, 15 May 2020 (https://www.iaru.org/wp-content/uploads/2019/12/instructions_iaru_amateur_satellite_coordination_request.pdf). Confiance de la fiche : confirmé. Field list taken from GenCube research note 02 (15 December 2026), section C.1. Section numbers are those of the form as recorded there; sections 7 to 10 were not recorded.
- **Produit le :** 2026-12-15
- **Champs :** rempli 11, manquant 26, à rédiger 3, sans objet 0

## 0. Gestion du document

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Date de la demande | 2026-12-15 | rempli |  | mission | Form section 0; confirmé |
| Version de cette demande | 0.1 | rempli |  | mission | Form section 0; confirmé |

## 1. Engin spatial

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Nom de l'engin spatial, tel qu'il figure dans l'API | TEACH3U | rempli |  | mission | Form section 1; confirmé |
| Administration notificatrice | CAN | rempli |  | plateforme | Form section 1; confirmé |
| Numéro API/A, ou date d'envoi de l'API à l'administration |  | manquant | `inputs.filings.itu_api.reference` | mission | Form section 1; confirmé |

## 2. Titulaire

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Futur titulaire de la station spatiale (radioamateur certifié responsable de l'émetteur) |  | manquant | `organisation.amateur.licensee_name` | organisation | Form section 2; confirmé |
| Indicatif d'appel du titulaire |  | manquant | `organisation.amateur.call_sign` | organisation | Form section 2; confirmé |
| Courriel du titulaire |  | manquant | `organisation.amateur.email` | organisation | Form section 2; confirmé |

## 3. Organisations

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Organisation (club, université, école) |  | manquant | `organisation.legal_name` | organisation | Form section 3; confirmé |
| Association nationale de radioamateurs consultée *Au Canada, l'association membre de l'IARU est Radio Amateurs du Canada.* |  | manquant | `organisation.amateur.national_society` | organisation | Form section 3; confirmé |
| Organisation AMSAT consultée |  | manquant | `organisation.amateur.amsat_organisation` | organisation | Form section 3; confirmé |

## 4. Mission et spectre

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Type de mission (amateur, éducative ou les deux) | educational; research; earth_observation | rempli |  | mission | Form section 4; confirmé |
| Description du volet amateur |  | manquant | `inputs.purpose.amateur_component` | mission | Form section 4; confirmé |
| Bandes, par liaison | ttc: UHF; data-down: S | rempli |  | mission | Form section 4; confirmé |
| Fréquences d'émission proposées (MHz), par liaison *Proposées par le demandeur et arrêtées par le groupe.* | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Form section 4; confirmé |
| Plage et pas d'accord, par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.tuning_range`, `inputs.links.data-down.tuning_range` | plateforme | Form section 4; confirmé |
| PIRE (W), par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.eirp_dbw`, `inputs.links.data-down.eirp_dbw` | plateforme | Form section 4; confirmé |
| Désignation d'émission, par liaison | ttc: 15K4F1D; data-down: 2M00G1D | rempli |  | plateforme | Form section 4; confirmé |
| Description en clair de l'émission, par liaison | ttc: Gaussian minimum-shift keying, data; data-down: quadrature phase-shift keying, data | rempli |  | plateforme | Form section 4; confirmé |
| Zone de service |  | manquant | `inputs.platform.service_area` | plateforme | Form section 4; confirmé |
| Température de bruit du système de réception du satellite (K) | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.noise_temperature_k`, `inputs.links.data-down.noise_temperature_k` | plateforme | Form section 4; confirmé |
| Gain de l'antenne du satellite (dBi), par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.antenna_gain_dbi`, `inputs.links.data-down.antenna_gain_dbi` | plateforme | Form section 4; confirmé |
| Diagramme de l'antenne du satellite, par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.antenna_pattern`, `inputs.links.data-down.antenna_pattern` | plateforme | Form section 4; confirmé |
| Structure physique | CubeSat 3U, profil de dorsale GenCube GC-A | rempli |  | plateforme | Form section 4; confirmé |
| Description fonctionnelle |  | manquant | `inputs.platform.description` | plateforme | Form section 4; confirmé |
| Bilan de puissance |  | manquant | `inputs.analysis.power_budget_reference` | plateforme | Form section 4; confirmé |

## 5. Télécommande

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Fréquences de télécommande (MHz) | ttc: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz` | mission | Form section 5; confirmé |
| Désignation d'émission de la télécommande | ttc: 15K4F1D | rempli |  | plateforme | Form section 5; confirmé |
| Description du chiffrement de la télécommande *Les signaux d'amateur ne sont pas chiffrés, sauf la télécommande.* |  | manquant | `inputs.platform.command_cipher` | plateforme | Form section 5; confirmé |
| Bilan de liaison de la télécommande |  | manquant | `inputs.analysis.link_budget_reference` | mission | Form section 5; confirmé |
| Arrêt positif de l'émetteur |  | manquant | `inputs.platform.transmitter_shutoff` | plateforme | Form section 5; confirmé |
| Stations de télécommande, avec indicatif d'appel et emplacement |  | manquant | `organisation.earth_stations.name` | organisation | Form section 5; confirmé |
| Indicatif d'appel de chaque station de télécommande |  | manquant | `organisation.earth_stations.call_sign` | organisation | Form section 5; confirmé |
| Procédure d'arrêt (facultative) (facultatif) |  | à rédiger | rédigé ou signé par l'équipe | plateforme | Form section 5; confirmé |

## 6. Télémesure

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Fréquences de télémesure (MHz) | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Form section 6; confirmé |
| Désignation d'émission de la télémesure | ttc: 15K4F1D; data-down: 2M00G1D | rempli |  | plateforme | Form section 6; confirmé |
| Bilan de liaison de la télémesure |  | manquant | `inputs.analysis.link_budget_reference` | mission | Form section 6; confirmé |
| URL des formats et des équations de télémesure publiés *La modulation et les formats de télémesure sont publiés avant le lancement.* |  | manquant | `inputs.purpose.formats_published_url` | plateforme | Form section 6; confirmé |

## 11, 12. Déclaration et signature

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Déclaration de conformité au Règlement des radiocommunications |  | à rédiger | rédigé ou signé par l'équipe | mission | Form sections 11 and 12; confirmé |
| Signature du titulaire et date |  | à rédiger | rédigé ou signé par l'équipe | mission | Form sections 11 and 12; confirmé |

## Ce qu'il reste à rédiger par l'équipe

Ces éléments n'ont pas de chemin de données. L'équipe les rédige, les joint ou les signe.

- Procédure d'arrêt (facultative)
- Déclaration de conformité au Règlement des radiocommunications
- Signature du titulaire et date

## Droits

Montants lus aux dates indiquées. Vérifier le montant en vigueur auprès de l'autorité.

- aucun montant: aucun droit indiqué par l'IARU. Confiance de la fiche : confirmé.
