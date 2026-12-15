# Données du dépôt UIT : publication anticipée et notification (transmises par ISDE)

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Bureau des radiocommunications de l'UIT, par l'intermédiaire d'ISDE en qualité d'administration notificatrice
- **S'applique** oui. Un réseau non géostationnaire dans des bandes non soumises à coordination dépose une API au titre du numéro 9.1, puis une notification au titre de l'article 11. Seule l'administration peut déposer.
- **Mode de dépôt :** Les données sont saisies dans les logiciels du BR (SpaceCap pour la base de la fiche, GIMS pour les diagrammes), validées, puis envoyées par e-Submission de l'UIT par l'intermédiaire d'ISDE. Le livrable est une base de données au format du BR ; ce document est donc une fiche de données à saisir dans SpaceCap. Vérifier les versions des logiciels sur la page du BR avant usage.
- **Source de la liste des champs :** ITU BR presentation, WRS-22: Submission of API and notification, networks not subject to coordination; Radio Regulations Appendix 4, 2022 (https://www.itu.int/en/ITU-R/space/WRS22space/WRS-22_Submissiton%20of%20API%20and%20Notification%20not%20subj%20to%20coord%20_Ellie%202022%201025.pdf). Confiance de la fiche : confirmé. Element list taken from GenCube research note 02 (15 December 2026), sections B.1 and B.2. Appendix 4 item numbers are given only where the note records them.
- **Produit le :** 2026-12-15
- **Champs :** rempli 13, manquant 24, à rédiger 0, sans objet 10

## Variante: Filière ordinaire : API, puis notification

- API à envoyer au plus tôt sept ans et de préférence au plus tard deux ans avant la mise en service.
- Les autres administrations disposent de quatre mois pour formuler des observations après la publication (numéro 9.3).
- Notification dans les sept ans suivant la réception de l'API. Envoyée avec l'API, elle porte une date postérieure d'au moins quatre mois à la publication de l'API.
- Une demande du BR doit recevoir réponse dans les 30 jours, faute de quoi le dépôt reçoit une nouvelle date de réception.

## Niveau de la fiche

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Nom du réseau à satellite (nom enregistré à l'UIT) | TEACH3U | rempli |  | mission | Appendix 4, notice-level items; confirmé |
| Administration notificatrice | CAN | rempli |  | plateforme | Appendix 4, notice-level items; confirmé |
| Code de l'organisme d'exploitation |  | manquant | `organisation.licensee.itu_operating_agency` | organisation | Appendix 4, notice-level items; confirmé |
| Identifiant e-Submission de l'UIT (obtenu par l'intermédiaire d'ISDE) |  | manquant | `organisation.licensee.itu_esubmission_id` | organisation | s.5.2; confirmé |
| Indicateur de mission de courte durée | non | rempli |  | mission | Appendix 4, A.1.g; confirmé |
| Indicateur de constellation | non | rempli |  | mission | Appendix 4, notice-level items; confirmé |
| Date de mise en service (notification) |  | manquant | `inputs.schedule.entry_into_service` | mission | Appendix 4, notice-level items; confirmé |
| Période de validité (notification), années | 0.5 | rempli |  | mission | Appendix 4, notice-level items; confirmé |

## Orbite

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Corps de référence | Terre | rempli |  | plateforme | Appendix 4, A.4.b; confirmé |
| Nombre de plans orbitaux | 1 | rempli |  | mission | Appendix 4, A.4.b; confirmé |
| Inclinaison (degrés) |  | manquant | `mission.orbit.inclination_deg` | mission | Appendix 4, A.4.b; confirmé |
| Altitude de l'apogée (km) | 450 | rempli |  | mission | Appendix 4, A.4.b; confirmé |
| Altitude du périgée (km) | 450 | rempli |  | mission | Appendix 4, A.4.b; confirmé |
| Satellites par plan | 1 | rempli |  | mission | Appendix 4, A.4.b; confirmé |
| Indicateur d'héliosynchronisme | oui | rempli |  | mission | Appendix 4, A.4.b; confirmé |
| Angle de phase initial (constellations) |  | sans objet |  | mission | Appendix 4, A.4.b; confirmé |
| Argument du périgée (lorsque l'apogée diffère du périgée) |  | sans objet |  | mission | Appendix 4, A.4.b; confirmé |
| Longitude du nœud ascendant (constellations) |  | sans objet |  | mission | Appendix 4, A.4.b; confirmé |

## Faisceaux

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Désignation du faisceau d'émission ou de réception, par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.beam`, `inputs.links.data-down.beam` | plateforme | Appendix 4, beam items; confirmé |
| Gain de l'antenne du satellite, par liaison (dBi) | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.antenna_gain_dbi`, `inputs.links.data-down.antenna_gain_dbi` | plateforme | Appendix 4, beam items; confirmé |
| Diagramme de rayonnement copolaire : identifiant de la bibliothèque de diagrammes d'antenne, ou diagramme GIMS avec le gain de 0 à 180 degrés hors axe | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.antenna_pattern`, `inputs.links.data-down.antenna_pattern` | plateforme | Appendix 4, beam items; confirmé |

## Groupes d'assignations de fréquence

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Gamme de fréquences, limite inférieure (MHz), par liaison (API) *Le BR conseille de déposer une bande assez large dans l'API : une fréquence hors de la bande déposée exige une API nouvelle ou modifiée.* | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.api_range_mhz`, `inputs.links.data-down.api_range_mhz` | mission | Appendix 4, group items; confirmé |
| Gamme de fréquences, limite supérieure (MHz), par liaison (API) | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.api_range_mhz`, `inputs.links.data-down.api_range_mhz` | mission | Appendix 4, group items; confirmé |
| Fréquence assignée (MHz), par liaison (notification) | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Appendix 4, group items; confirmé |
| Largeur de bande assignée (kHz), par liaison (notification) | ttc: 15.36; data-down: 2000 | rempli |  | mission | Appendix 4, group items; confirmé |
| Classe de station, par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.class_of_station`, `inputs.links.data-down.class_of_station` | mission | Appendix 4, group items; confirmé |
| Nature du service, par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.nature_of_service`, `inputs.links.data-down.nature_of_service` | mission | Appendix 4, group items; confirmé |
| Polarisation, par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.polarisation`, `inputs.links.data-down.polarisation` | plateforme | Appendix 4, group items; confirmé |

## Émissions

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Désignation d'émission, par liaison | ttc: 15K4F1D; data-down: 2M00G1D | rempli |  | plateforme | Appendix 4, emission items; confirmé |
| Fréquence porteuse (MHz), par liaison | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | Appendix 4, emission items; confirmé |
| Puissance de crête totale maximale (W), par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.tx_power_w`, `inputs.links.data-down.tx_power_w` | plateforme | Appendix 4, emission items; confirmé |
| Densité de puissance maximale (dBW/Hz), par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.power_density_dbw_hz`, `inputs.links.data-down.power_density_dbw_hz` | plateforme | Appendix 4, emission items; confirmé |

## Zone de service

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Zone de service (saisie comme diagramme GIMS et liée par numéro) |  | manquant | `inputs.platform.service_area` | plateforme | Appendix 4, service area; confirmé |

## Stations terriennes associées

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Nom de la station terrienne |  | manquant | `organisation.earth_stations.name` | plateforme | Appendix 4, associated earth station items; confirmé |
| Pays |  | manquant | `organisation.earth_stations.country` | plateforme | Appendix 4, associated earth station items; confirmé |
| Latitude (doit se trouver dans le pays indiqué) |  | manquant | `organisation.earth_stations.latitude_deg` | plateforme | Appendix 4, associated earth station items; confirmé |
| Longitude |  | manquant | `organisation.earth_stations.longitude_deg` | plateforme | Appendix 4, associated earth station items; confirmé |
| Gain d'antenne (dBi) |  | manquant | `organisation.earth_stations.antenna.tx_gain_dbi` | plateforme | Appendix 4, associated earth station items; confirmé |
| Diagramme d'antenne |  | manquant | `organisation.earth_stations.antenna.pattern` | plateforme | Appendix 4, associated earth station items; confirmé |
| Température de bruit du système de réception (K) |  | manquant | `organisation.earth_stations.radio.noise_temperature_k` | plateforme | Appendix 4, associated earth station items; confirmé |

## Stations spatiales associées

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Nom de réseau UIT de l'autre extrémité d'une liaison inter-satellites |  | sans objet |  | mission | Appendix 4, associated space station items; confirmé |

## Capteurs (service d'exploration de la Terre par satellite)

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Capteur actif : puissance d'émission, durée d'impulsion, fréquence de répétition, largeur de bande de bruit du récepteur, température de bruit |  | sans objet |  | plateforme | Appendix 4, sensor items; confirmé |
| Capteur passif : largeur de bande observée et sensibilité |  | sans objet |  | plateforme | Appendix 4, sensor items; confirmé |

## Engagements de mission de courte durée

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Engagement au titre du point A.24.a (notification) |  | sans objet |  | mission | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmé |
| Nombre de satellites (10 au plus) |  | sans objet |  | mission | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmé |
| Période de validité (trois ans au plus à compter du lancement) |  | sans objet |  | mission | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmé |
| Moyen de cesser immédiatement les émissions |  | sans objet |  | plateforme | Resolution 32 (WRC-19); Appendix 4, A.24.a; confirmé |

## Droits

Montants lus aux dates indiquées. Vérifier le montant en vigueur auprès de l'autorité.

- 570.00 CHF: API, réseau non soumis à coordination, forfait (décision 482 du Conseil) (2024). Confiance de la fiche : confirmé. Lu dans des diapositives du BR de 2024. On ignore si le montant a changé après la révision de la décision 482 en 2024-2025.
- 7,030.00 CHF: notification, réseau non géostationnaire non soumis à coordination (catégorie N4), forfait (2024). Confiance de la fiche : confirmé. Même réserve que pour le montant de l'API. Le paiement est dû six mois après la date de la facture ; les dépôts impayés sont annulés.
- 0.00 CHF: dépôt ne contenant que le service d'amateur par satellite : non facturé. Confiance de la fiche : confirmé.
