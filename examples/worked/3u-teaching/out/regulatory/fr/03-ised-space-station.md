# Demande de licence de spectre de station spatiale (ISDE, CPC-2-6-02)

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Innovation, Sciences et Développement économique Canada (ISDE)
- **S'applique** oui. Requise avant l'exploitation de tout satellite canadien, dans tous les services par satellite, y compris le service d'amateur.
- **Mode de dépôt :** Déposée en ligne dans le Système de gestion du spectre d'ISDE. ISDE n'utilise pas de formulaire papier numéroté pour cette demande.
- **Source de la liste des champs :** CPC-2-6-02, Licensing of Space Stations, Issue 7, April 2026 (https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/learn-more/key-documents/procedures/client-procedures-circulars-cpc/cpc-2-6-02-licensing-space-stations). Confiance de la fiche : confirmé. Field list taken from GenCube research note 02 (15 December 2026), section A.4. Clause numbers below section level were not recorded there.
- **Produit le :** 2026-12-15
- **Champs :** rempli 13, manquant 42, à rédiger 3, sans objet 1

## Généralités

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Demandeur (dénomination sociale) |  | manquant | `organisation.legal_name` | organisation | s.5, General; confirmé |
| Adresse du demandeur |  | manquant | `organisation.address` | organisation | s.5, General; confirmé |
| Personne-ressource |  | manquant | `organisation.contacts.regulatory.name` | organisation | s.5, General; confirmé |
| Courriel de la personne-ressource |  | manquant | `organisation.contacts.regulatory.email` | organisation | s.5, General; confirmé |
| Téléphone de la personne-ressource |  | manquant | `organisation.contacts.regulatory.phone` | organisation | s.5, General; confirmé |
| Nom du satellite ou du système | GenCube worked example: 3U teaching mission | rempli |  | mission | s.5, General; confirmé |
| Catégorie de licence demandée (standard, développement, temporaire) *Tirée de la recommandation de filière. ISDE décide de la catégorie.* | developmental | rempli |  | mission | s.7.1.2, s.7.3, s.7.4; confirmé |
| Fréquences demandées, par bande | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | s.5, General; confirmé |
| Quantité de spectre par bande (kHz) | ttc: 15.36; data-down: 2000 | rempli |  | mission | s.5, General; confirmé |
| Sens de chaque liaison | ttc: both; data-down: downlink | rempli |  | mission | s.5, General; confirmé |
| Type d'orbite | sso | rempli |  | mission | s.5, General; confirmé |
| Service de radiocommunication de chaque liaison | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].service`, `mission.radio_plan[data-down].service` | mission | s.5, General; confirmé |
| Zones de service |  | manquant | `inputs.platform.service_area` | plateforme | s.5, General; confirmé |
| Capacité *Rédigé pour les systèmes commerciaux ; un CubeSat non commercial indiquerait normalement « sans objet » ou demanderait une dérogation (non confirmé).* |  | manquant | `inputs.platform.capacity_statement` | plateforme | s.5, General; inconnu |
| Date de mise en service |  | manquant | `inputs.schedule.entry_into_service` | mission | s.5, General; confirmé |
| Durée de vie prévue (années) | 0.5 | rempli |  | mission | s.5, General; confirmé |

## Admissibilité

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Déclaration d'admissibilité au titre de l'article 9 du Règlement sur la radiocommunication *L'admissibilité ne peut pas faire l'objet d'une dérogation.* |  | manquant | `organisation.eligibility_statement` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmé |
| Dénomination de constitution |  | manquant | `organisation.incorporation.name` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmé |
| Date de constitution |  | manquant | `organisation.incorporation.date` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmé |
| Territoire de constitution |  | manquant | `organisation.incorporation.jurisdiction` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmé |
| Numéro de constitution |  | manquant | `organisation.incorporation.number` | organisation | s.5, Eligibility; Radiocommunication Regulations s.9; confirmé |

## Direction et contrôle canadiens

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Emplacement de l'installation de contrôle (centre d'exploitation du réseau) |  | manquant | `organisation.control_centre.address` | organisation | s.5, Canadian direction and control; Annex B; confirmé |
| Pays du centre de contrôle |  | manquant | `organisation.control_centre.country` | organisation | s.5, Canadian direction and control; Annex B; confirmé |
| Déclaration selon laquelle du personnel canadien peut commander le satellite |  | manquant | `organisation.control_centre.canadian_staff_statement` | organisation | s.5, Canadian direction and control; Annex B; confirmé |
| Stations principales de télémesure, de poursuite et de télécommande |  | manquant | `organisation.earth_stations.name` | organisation | s.5, Canadian direction and control; Annex B; confirmé |
| Pays de chaque station |  | manquant | `organisation.earth_stations.country` | organisation | s.5, Canadian direction and control; Annex B; confirmé |
| Lettre et contrat pour les installations de tiers (annexe B) |  | manquant (peut ne pas s'appliquer) | `organisation.control_centre.third_party_agreement` | mission | s.5, Canadian direction and control; Annex B; confirmé |

## Conformité relative au spectre

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Déclaration de conformité aux articles 3, 4, 5, 21 et 22 du Règlement des radiocommunications, aux renvois et aux résolutions de l'UIT et du SFCG *Le dossier énumère l'attribution et les renvois de chaque bande demandée ; l'équipe rédige la déclaration.* |  | à rédiger | rédigé ou signé par l'équipe | plateforme | s.5, Spectrum compliance; confirmé |
| Attribution et renvois correspondant à chaque liaison | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | s.5, Spectrum compliance; confirmé |

## Plan technique

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Architecture du système |  | manquant | `inputs.platform.description` | plateforme | s.5, Technical plan; confirmé |
| Installations au sol |  | manquant | `mission.ground_stations.name` | mission | s.5, Technical plan; confirmé |
| Cartes de couverture et de faisceaux |  | manquant | `inputs.platform.coverage_statement` | plateforme | s.5, Technical plan; confirmé |
| Nombre de satellites | 1 | rempli |  | mission | s.5, Technical plan; confirmé |
| Nombre de plans orbitaux | 1 | rempli |  | mission | s.5, Technical plan; confirmé |
| Inclinaison (degrés) |  | manquant | `mission.orbit.inclination_deg` | mission | s.5, Technical plan; confirmé |
| Altitude de l'apogée (km) | 450 | rempli |  | mission | s.5, Technical plan; confirmé |
| Altitude du périgée (km) | 450 | rempli |  | mission | s.5, Technical plan; confirmé |
| Ascension droite ou longitude du nœud ascendant *Un lancement partagé fixe cette valeur tardivement ; indiquer la valeur attendue puis la mettre à jour.* |  | manquant | `inputs.orbit.raan_deg` | mission | s.5, Technical plan; confirmé |
| Angle de phase initial |  | manquant | `inputs.orbit.initial_phase_deg` | mission | s.5, Technical plan; confirmé |
| Argument du périgée |  | manquant | `inputs.orbit.argument_of_perigee_deg` | mission | s.5, Technical plan; confirmé |
| Plus petite dimension du satellite, éléments déployables exclus (cm) | 10 | rempli |  | plateforme | D9; confirmé |

## Évitement des collisions

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Méthode d'évitement des collisions |  | manquant | `inputs.debris.avoidance_method` | plateforme | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmé |
| Déclaration sur la propulsion (exigée si l'apogée dépasse 600 km) |  | sans objet |  | plateforme | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmé |
| Probabilité de collision avec des objets de plus de 10 cm |  | manquant | `inputs.debris.collision_probability_large` | mission | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmé |
| Probabilité de collision avec des débris plus petits |  | manquant | `inputs.debris.collision_probability_small` | mission | s.5, Collision; Decision SMSE-009-26 D6, D7, D15; confirmé |

## Plan de réduction des débris

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Méthode de désorbitation, décrite au niveau opérationnel | Rentrée naturelle depuis 450 km ; ni propulsion ni dispositif d'élimination. | rempli |  | plateforme | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmé |
| Durée en orbite après la fin de la vie opérationnelle (années) | 3.49 | rempli |  | mission | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmé |
| Probabilité de réussite de l'élimination |  | manquant | `inputs.debris.disposal_reliability` | plateforme | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmé |
| Évaluation de l'environnement orbital : satellites à moins de 30 km de l'orbite proposée |  | manquant | `inputs.debris.objects_within_30km` | mission | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmé |
| Outil et version utilisés pour l'évaluation |  | manquant | `inputs.debris.tool` | mission | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmé |
| Procédures de conjonction et seuils d'intervention |  | manquant | `organisation.conjunction_procedures` | organisation | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmé |
| Mesures de rechange pour un satellite peu ou pas manœuvrable |  | manquant | `inputs.debris.alternative_measures` | plateforme | s.5, Debris mitigation plan; Decision SMSE-009-26; confirmé |
| Service de connaissance de la situation spatiale auprès duquel l'exploitant s'inscrit |  | manquant | `organisation.ssa.provider` | organisation | D4, D5; confirmé |
| Personne joignable en tout temps pour les alertes de conjonction |  | manquant | `organisation.contacts.operations_24_7.name` | organisation | D4, D5; confirmé |

## Affidavit

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Affidavit financier et opérationnel signé et notarié, signé dans les 60 jours précédant le dépôt |  | à rédiger | rédigé ou signé par l'équipe | mission | s.5, Affidavit; confirmé |
| Signataire (chef de la direction, chef des finances ou équivalent) |  | manquant | `organisation.contacts.signing_officer.name` | organisation | s.5, Affidavit; confirmé |

## Couverture, bilans de liaison, efficacité spectrale et dérogations

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Bilans de liaison |  | manquant | `inputs.analysis.link_budget_reference` | mission | s.5.1.9; Annexes A and C; confirmé |
| Demandes de dérogation : paramètre, justification, démonstration de l'absence de brouillage préjudiciable *Les exigences auxquelles ISDE déroge pour un CubeSat universitaire ne sont pas établies.* |  | à rédiger | rédigé ou signé par l'équipe | mission | s.5.1.9; Annexes A and C; inconnu |

## Dépôt auprès de l'UIT

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Dépôt UIT transmis par ISDE (référence et date) *Le dépôt UIT peut précéder cette demande de six mois au plus, et cette demande doit suivre dans les six mois de la transmission du dépôt par ISDE.* |  | manquant | `inputs.filings.itu_api.reference` | mission | s.5.2; confirmé |

## Ce qu'il reste à rédiger par l'équipe

Ces éléments n'ont pas de chemin de données. L'équipe les rédige, les joint ou les signe.

- Déclaration de conformité aux articles 3, 4, 5, 21 et 22 du Règlement des radiocommunications, aux renvois et aux résolutions de l'UIT et du SFCG
- Affidavit financier et opérationnel signé et notarié, signé dans les 60 jours précédant le dépôt
- Demandes de dérogation : paramètre, justification, démonstration de l'absence de brouillage préjudiciable

## Règles de procédure

- Premier arrivé, premier servi.
- Aucune modification pendant l'examen : retirer la demande et la déposer de nouveau.
- Deux demandes en instance au plus par demandeur et ses affiliés.
- Une licence et un droit par bande de fréquences.
- Demandes de modification au moins 60 jours avant le lancement ; rapport annuel au plus tard le 31 mars (conditions de licence N2).

## Droits

Montants lus aux dates indiquées. Vérifier le montant en vigueur auprès de l'autorité.

- 136.13 CAD: par MHz de spectre assigné, par an (2026-2027). Confiance de la fiche : confirmé.
- 327.13 CAD: minimum par bande assignée, par an (2026-2027). Confiance de la fiche : confirmé.
- 327.13 CAD: licence de développement, forfait, par an (2026-2027). Confiance de la fiche : confirmé.
- 327.13 CAD: service de radioamateur, forfait, par an (2026-2027). Confiance de la fiche : confirmé.

## Lois et politiques en attente

Aucun des éléments suivants n'est en vigueur, et aucun n'est appliqué dans ce dossier.

- **Consultation d'ISDE sur une éventuelle loi sur l'espace** Publiée du 20 au 22 octobre 2026 ; observations attendues au plus tard le 21 décembre 2026. Connue par des résumés de cabinets d'avocats et de la presse spécialisée ; la page d'ISDE et le numéro du document n'ont pas été trouvés. Licences par mission ; les débris, l'évitement des collisions et l'élimination pourraient sortir des conditions de licence de spectre ; l'assurance, l'indemnisation et les limites de responsabilité figurent parmi les sujets. Décrite comme laissant en place les processus actuels pour l'instant.
- **Cadre de délivrance de licences d'ISDE pour 2025-2110 MHz et 2200-2290 MHz** Consultation close le 4 novembre 2026 ; cadre définitif visé pour le printemps 2027. Vise les lanceurs et l'entretien en orbite dans la bande S. Pertinent pour une mission utilisant la bande S pour la télémesure, la poursuite et la télécommande.
- **Processus simplifié de délivrance de licences pour les petits satellites** La décision SMSE-009-26 indique qu'un processus simplifié pour les petits satellites sortait du cadre de cette consultation et pourrait faire l'objet d'une consultation ultérieure. Aucune procédure en vigueur. Modifierait la recommandation de filière.

## Coordonnées

- Demandes: satelliteauthorization-autorisationsatellite@ised-isde.gc.ca
- Coordination UIT: satcoord-coordsat@ised-isde.gc.ca
- Politique sur les débris: satelliteplanning-planificationsatellite@ised-isde.gc.ca
