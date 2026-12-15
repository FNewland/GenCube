# Demande de licence d'exploitation de système de télédétection spatiale (LSTS, Affaires mondiales Canada)

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Affaires mondiales Canada, Section de la réglementation spatiale
- **S'applique** oui. Lorsque le satellite peut capter la surface de la Terre au moyen d'ondes électromagnétiques. La Loi, le Règlement et le guide ne fixent aucun seuil de résolution, de masse ou propre aux CubeSats. Affaires mondiales Canada décide au cas par cas si un capteur donné est visé, et la consultation préalable tranche la question.
- **Mode de dépôt :** La demande est un dossier de documents ; il n'existe pas de formulaire de demande. Communiquer d'abord avec un agent des licences (RSSSA-LSTS@international.gc.ca). Affaires mondiales Canada fixe ensuite la voie : demande complète (annexe C du guide) ou demande réduite en plusieurs étapes (annexe D du guide, indiquée comme en révision dans l'exemplaire lu).
- **Source de la liste des champs :** Remote Sensing Space Systems Regulations, SOR/2007-66, Schedule 1, Not amended since 2007 (https://laws-lois.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html). Confiance de la fiche : confirmé. Item list paraphrased in GenCube research note 02 (15 December 2026), section D.3. Supporting documents from the operating licence application guide, version 2.1, 16 October 2023, Annex A.
- **Produit le :** 2026-12-15
- **Champs :** rempli 10, manquant 45, à rédiger 7, sans objet 0

## Demandeur (points 1 à 6, 8)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Point 1 : nom du demandeur |  | manquant | `organisation.legal_name` | organisation | Schedule 1, item 1; confirmé |
| Point 1 : coordonnées du demandeur |  | manquant | `organisation.address` | organisation | Schedule 1, item 1; confirmé |
| Point 2 : personne-ressource proposée |  | manquant | `organisation.contacts.rsssa.name` | organisation | Schedule 1, item 2; confirmé |
| Point 3 : formulaires de sécurité de la personne-ressource (TBS/SCT 330-23, 330-47, 330-60 et formulaire C216-C de la GRC) *Formulaires personnels. La personne les remplit ; GenCube n'en conserve aucun contenu.* |  | à rédiger | rédigé ou signé par l'équipe | organisation | Schedule 1, item 3; confirmé |
| Point 4 : documents de constitution ou d'enregistrement (demandeurs non gouvernementaux) |  | manquant | `organisation.incorporation.number` | organisation | Schedule 1, item 4; confirmé |
| Point 4 : chef de la direction et administrateurs |  | manquant | `organisation.ownership.directors` | organisation | Schedule 1, item 4; confirmé |
| Point 4 : dirigeants responsables de l'exploitation |  | manquant | `organisation.ownership.operations_officers` | organisation | Schedule 1, item 4; confirmé |
| Point 4 : propriétaires de 10 % ou plus et personnes exerçant le contrôle |  | manquant | `organisation.ownership.owners_10_percent` | organisation | Schedule 1, item 4; confirmé |
| Point 5 : créanciers garantis |  | manquant | `organisation.ownership.secured_creditors` | organisation | Schedule 1, item 5; confirmé |
| Point 6 : créanciers détenant plus de 5 % de la dette totale |  | manquant | `organisation.ownership.creditors_over_5_percent` | organisation | Schedule 1, item 6; confirmé |
| Point 8 : adresse où les registres sont conservés |  | manquant | `organisation.records_address` | organisation | Schedule 1, item 8; confirmé |

## Communication des données (point 7)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Point 7 : plans de communication des données brutes et des produits, y compris l'accès des États observés et tout accès préférentiel ou exclusif |  | manquant | `inputs.data_policy.communication_plan` | mission | Schedule 1, item 7; confirmé |

## Système, lancement et orbite (points 9 à 11)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Point 9 : nom du système | GenCube worked example: 3U teaching mission | rempli |  | mission | Schedule 1, item 9; confirmé |
| Point 9 : description du système | Un satellite 3U d'enseignement avec une caméra réalisée par l'équipe, montée sur un plateau. Exemple détaillé de la gamme ; ce n'est pas une conception de vol. | rempli |  | mission | Schedule 1, item 9; confirmé |
| Point 9 : nombre de satellites | 1 | rempli |  | mission | Schedule 1, item 9; confirmé |
| Point 9 : dates d'exploitation |  | manquant | `inputs.schedule.entry_into_service` | mission | Schedule 1, item 9; confirmé |
| Point 9 : durée de la mission (années) | 0.5 | rempli |  | mission | Schedule 1, item 9; confirmé |
| Point 10 : date du lancement | 2029-06-15 | rempli |  | mission | Schedule 1, item 10; confirmé |
| Point 10 : lanceur |  | manquant | `inputs.launch.vehicle` | mission | Schedule 1, item 10; confirmé |
| Point 10 : site de lancement |  | manquant | `inputs.launch.site` | mission | Schedule 1, item 10; confirmé |
| Point 11 : orbite nominale, altitudes de l'apogée et du périgée (km) | 450 x 450 km | rempli |  | mission | Schedule 1, item 11; confirmé |
| Point 11 : inclinaison (degrés) |  | manquant | `mission.orbit.inclination_deg` | mission | Schedule 1, item 11; confirmé |
| Point 11 : tolérances de l'orbite |  | manquant | `inputs.orbit.tolerances` | mission | Schedule 1, item 11; confirmé |
| Point 11 : période orbitale (minutes) | 93.59 | rempli |  | mission | Schedule 1, item 11; confirmé |
| Point 11 : cycle de répétition |  | manquant | `inputs.orbit.repeat_cycle` | mission | Schedule 1, item 11; confirmé |
| Point 11 : heure de passage à l'équateur (orbite héliosynchrone) | 10:30 | rempli |  | mission | Schedule 1, item 11; confirmé |

## Élimination du satellite (point 12)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Point 12 : risque lié aux débris et stratégie de réduction |  | manquant | `inputs.debris.mitigation_strategy` | plateforme | Schedule 1, item 12; confirmé |
| Point 12 : méthode d'élimination | Rentrée naturelle depuis 450 km ; ni propulsion ni dispositif d'élimination. | rempli |  | plateforme | Schedule 1, item 12; confirmé |
| Point 12 : fiabilité de la méthode d'élimination |  | manquant | `inputs.debris.disposal_reliability` | plateforme | Schedule 1, item 12; confirmé |
| Point 12 : durée de l'élimination (années) | 3.49 | rempli |  | mission | Schedule 1, item 12; confirmé |
| Point 12 : probabilité de perte de vie |  | manquant | `inputs.debris.casualty_probability` | mission | Schedule 1, item 12; confirmé |
| Point 12 : débris susceptibles d'atteindre la Terre et zone d'impact |  | manquant | `inputs.debris.surviving_debris` | mission | Schedule 1, item 12; confirmé |
| Point 12 : matières dangereuses |  | manquant | `inputs.platform.hazardous_materials` | plateforme | Schedule 1, item 12; confirmé |
| Point 12 : orbites d'élimination |  | manquant | `inputs.debris.disposal_orbit` | mission | Schedule 1, item 12; confirmé |
| Point 12 : débris issus de l'exploitation normale, des fragmentations et des collisions |  | manquant | `inputs.debris.operational_debris` | plateforme | Schedule 1, item 12; confirmé |

## Description technique du satellite (point 13)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Point 13 : dessin du satellite |  | manquant | `inputs.platform.drawing_reference` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : traitement des données |  | manquant | `inputs.platform.data_handling` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : navigation et commande d'attitude |  | manquant | `inputs.platform.attitude_control` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : propulsion, y compris l'ergol réservé à l'élimination |  | manquant | `inputs.platform.propulsion_description` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : modes du capteur |  | manquant | `inputs.payload_sensor.modes` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : résolution du capteur à l'altitude de la mission (m) |  | manquant | `inputs.payload_sensor.resolution_m` | mission | Schedule 1, item 13; confirmé |
| Point 13 : bandes spectrales et polarisation |  | manquant | `inputs.payload_sensor.spectral_bands` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : champ de vision (degrés) |  | manquant | `inputs.payload_sensor.field_of_view_deg` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : précision de géolocalisation et étalonnage |  | manquant | `inputs.payload_sensor.geolocation_accuracy` | plateforme | Schedule 1, item 13; confirmé |
| Point 13 : délai minimal entre l'acquisition et la livraison |  | manquant | `inputs.data_policy.minimum_delivery_time` | mission | Schedule 1, item 13; confirmé |

## Plan de protection des commandes (points 14 à 21)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Points 14 à 21 : plan de protection des commandes (stratégie ; installations et emplacements ; schémas fonctionnels avec coordonnées et masques des stations ; architecture de la liaison montante, protocoles, chiffrement et gestion des clés ; formats et priorités des commandes ; déroulement pas à pas ; sécurité du personnel, des lieux et de l'information ; mesures d'accès prioritaire et d'interruption) *Rédigé par l'équipe. Les clés et le détail du chiffrement n'entrent jamais dans les fichiers GenCube.* |  | manquant | `organisation.security.command_protection_plan_reference` | plateforme | Schedule 1, items 14 to 21; confirmé |
| Point 15 : installations de commande et leurs emplacements |  | manquant | `organisation.earth_stations.name` | organisation | Schedule 1, item 15; confirmé |
| Point 16 : latitudes des stations de télémesure, de poursuite et de télécommande |  | manquant | `organisation.earth_stations.latitude_deg` | organisation | Schedule 1, item 16; confirmé |
| Point 17 : fréquences de liaison montante (MHz) | ttc: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz` | mission | Schedule 1, item 17; confirmé |

## Plan de protection des données (points 22 à 30)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Points 22 à 29 : plan de protection des données (stratégie ; installations ; schémas fonctionnels avec coordonnées et masques des stations au sol ; architecture de la liaison descendante, chiffrement et gestion des clés ; formats des données brutes et des produits et traitements modifiant la qualité de l'image ; diagramme de flux ; mesures de protection ; mesures de respect des restrictions de la licence) |  | manquant | `organisation.security.data_protection_plan_reference` | plateforme | Schedule 1, items 22 to 29; confirmé |
| Point 25 : fréquences de liaison descendante (MHz) | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Schedule 1, item 25; confirmé |
| Point 30 : plan unique de protection des commandes et des données (option) (facultatif) |  | manquant | `organisation.security.combined_plan` | organisation | Schedule 1, item 30; confirmé |

## Entités affiliées et participants au système (points 31, 32)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Point 31 : entités affiliées et leurs rôles |  | manquant | `organisation.ownership.affiliated_entities` | mission | Schedule 1, item 31; confirmé |
| Point 32 : participants au système (par exemple un exploitant tiers de station au sol), avec leurs installations et une copie de chaque entente |  | manquant | `inputs.data_policy.system_participants` | mission | Schedule 1, item 32; confirmé |

## Documents à l'appui (guide, annexe A)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Plan d'élimination du système avec les arrangements de garantie (Loi, article 9) |  | à rédiger | rédigé ou signé par l'équipe | mission | Guide, Annex A; confirmé |
| Licence de radiocommunication d'ISDE (référence) |  | manquant | `inputs.filings.ised_space_station.reference` | mission | Guide, Annex A; confirmé |
| Enregistrement UIT (référence) |  | manquant | `inputs.filings.itu_api.reference` | mission | Guide, Annex A; confirmé |
| Méthode de chiffrement |  | à rédiger | rédigé ou signé par l'équipe | plateforme | Guide, Annex A; confirmé |
| Plan du réseau et liste des équipements |  | à rédiger | rédigé ou signé par l'équipe | plateforme | Guide, Annex A; confirmé |
| Dessins des stations au sol, permis municipaux, approbation environnementale |  | à rédiger | rédigé ou signé par l'équipe | plateforme | Guide, Annex A; confirmé |
| Contrat de licence d'utilisateur final |  | à rédiger | rédigé ou signé par l'équipe | mission | Guide, Annex A; confirmé |
| Plan de disposition des données |  | à rédiger | rédigé ou signé par l'équipe | plateforme | Guide, Annex A; confirmé |

## Ce qu'il reste à rédiger par l'équipe

Ces éléments n'ont pas de chemin de données. L'équipe les rédige, les joint ou les signe.

- Point 3 : formulaires de sécurité de la personne-ressource (TBS/SCT 330-23, 330-47, 330-60 et formulaire C216-C de la GRC)
- Plan d'élimination du système avec les arrangements de garantie (Loi, article 9)
- Méthode de chiffrement
- Plan du réseau et liste des équipements
- Dessins des stations au sol, permis municipaux, approbation environnementale
- Contrat de licence d'utilisateur final
- Plan de disposition des données

## Droits

Montants lus aux dates indiquées. Vérifier le montant en vigueur auprès de l'autorité.

- aucun montant: aucun droit de demande trouvé dans le Règlement ni dans le guide. Confiance de la fiche : inconnu.

## Lois et politiques en attente

Aucun des éléments suivants n'est en vigueur, et aucun n'est appliqué dans ce dossier.

- **Consultation d'ISDE sur une éventuelle loi sur l'espace** Publiée du 20 au 22 octobre 2026 ; observations attendues au plus tard le 21 décembre 2026. Connue par des résumés de cabinets d'avocats et de la presse spécialisée ; la page d'ISDE et le numéro du document n'ont pas été trouvés. Licences par mission ; les débris, l'évitement des collisions et l'élimination pourraient sortir des conditions de licence de spectre ; l'assurance, l'indemnisation et les limites de responsabilité figurent parmi les sujets. Décrite comme laissant en place les processus actuels pour l'instant.
- **Examen du Règlement sur les systèmes de télédétection spatiale** Affaires mondiales Canada indique que le Règlement est en cours d'examen, résultat visé : modification, échéance « moyen terme » (page modifiée le 29 mai 2025). Prochain examen prévu par la loi en 2027. Aucune modification apportée aux dates consultées. Pourrait modifier le contenu de la demande et la voie de demande réduite (l'annexe D du guide est indiquée comme en révision).

## Coordonnées

- Agent des licences: RSSSA-LSTS@international.gc.ca
