# Évaluation de la réduction des débris au regard de la décision SMSE-009-26 (intrant de la demande à ISDE)

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Innovation, Sciences et Développement économique Canada (ISDE)
- **S'applique** oui. Les exigences de la demande ont pris effet à la publication de la décision. Les conditions de licence mises à jour visent les satellites lancés deux ans ou plus après la publication, donc à partir d'avril 2028 environ (D18, D19).
- **Mode de dépôt :** Jointe à la demande de licence de station spatiale comme plan de réduction des débris. Les chiffres proviennent de l'analyse de conception ; GenCube les compare à chaque règle et ne les calcule pas ici.
- **Source de la liste des champs :** Decision on debris mitigation licensing requirements and conditions, SMSE-009-26, April 2026 (https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486). Confiance de la fiche : confirmé. Rules taken from GenCube research note 02 (15 December 2026), section A.3.
- **Produit le :** 2026-12-15
- **Champs :** rempli 7, manquant 11, à rédiger 0, sans objet 0

## Valeurs tirées de l'analyse de conception

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Plus petite dimension, éléments déployables exclus (cm) | 10 | rempli |  | plateforme | D9; confirmé |
| Altitude de l'apogée (km) | 450 | rempli |  | mission | D15; confirmé |
| Masse (kg) |  | manquant | `inputs.platform.mass_kg` | mission | D3; confirmé |
| Rapport surface sur masse (m2/kg) |  | manquant | `inputs.platform.area_to_mass_m2_per_kg` | mission | D3; confirmé |
| Propulsion active installée | non | rempli |  | plateforme | D15; confirmé |
| Durée de vie orbitale depuis le déploiement (années) | 3.99 | rempli |  | mission | D10; confirmé |
| Durée en orbite après la fin de la vie opérationnelle (années) | 3.49 | rempli |  | mission | D10; confirmé |
| Origine des durées de vie (calculées par l'analyse, ou déclarées) | Calculé : durée de vie orbitale de 3.99 ans d'après gencube.analysis (cas d'activité solaire low, le plus long), moins une vie opérationnelle de 0.5 ans. | rempli |  | mission | D10; confirmé |
| Méthode d'élimination | Rentrée naturelle depuis 450 km ; ni propulsion ni dispositif d'élimination. | rempli |  | plateforme | D10; confirmé |
| Probabilité de réussite de l'élimination |  | manquant | `inputs.debris.disposal_reliability` | plateforme | D11; confirmé |
| Probabilité de collision, objets de plus de 10 cm |  | manquant | `inputs.debris.collision_probability_large` | mission | D6; confirmé |
| Probabilité de collision, débris plus petits |  | manquant | `inputs.debris.collision_probability_small` | mission | D7; confirmé |
| Satellites prévus et en service à moins de 30 km de l'orbite |  | manquant | `inputs.debris.objects_within_30km` | mission | D1; confirmé |
| Outil et version utilisés |  | manquant | `inputs.debris.tool` | mission | D1, D7; confirmé |
| Procédures de conjonction et seuils |  | manquant | `organisation.conjunction_procedures` | organisation | D8; confirmé |
| Mesures de rechange sans propulsion |  | manquant | `inputs.debris.alternative_measures` | plateforme | D8; confirmé |
| Service de connaissance de la situation spatiale |  | manquant | `organisation.ssa.provider` | organisation | D4, D5; confirmé |
| Personne joignable en tout temps |  | manquant | `organisation.contacts.operations_24_7.name` | organisation | D4, D5; confirmé |

## Règles de la décision

La vérification de chaque règle se trouve dans debris-check.md.

## Points ouverts

- Les conditions de licence (N2) ont été résumées dans la recherche comme exigeant une « rentrée contrôlée » dans les cinq ans, alors que la décision parle de désorbitation. Un CubeSat rentre de façon non contrôlée. Lire le libellé de N2 avant d'énoncer l'exigence.
- Aucun seuil de risque pour les personnes ni règle de passivation n'ont été trouvés dans le texte de la décision consulté. Le Règlement de la LSTS demande la probabilité de perte de vie et les débris survivants.

## Lois et politiques en attente

Aucun des éléments suivants n'est en vigueur, et aucun n'est appliqué dans ce dossier.

- **Consultation d'ISDE sur une éventuelle loi sur l'espace** Publiée du 20 au 22 octobre 2026 ; observations attendues au plus tard le 21 décembre 2026. Connue par des résumés de cabinets d'avocats et de la presse spécialisée ; la page d'ISDE et le numéro du document n'ont pas été trouvés. Licences par mission ; les débris, l'évitement des collisions et l'élimination pourraient sortir des conditions de licence de spectre ; l'assurance, l'indemnisation et les limites de responsabilité figurent parmi les sujets. Décrite comme laissant en place les processus actuels pour l'instant.
