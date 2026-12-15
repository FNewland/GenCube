# Vérification de la réduction des débris au regard de la décision SMSE-009-26

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

Chaque règle de la décision est comparée aux valeurs fournies par l'analyse de conception. GenCube ne calcule ici ni la durée de vie, ni la fiabilité, ni la probabilité de collision.

**Résultat d'ensemble :** ne peut pas être vérifiée

| Règle | Exigence | Valeur | Résultat |
|---|---|---|---|
| D9 | Un satellite en orbite basse mesure au moins 10 cm dans sa plus petite dimension, éléments déployables exclus. | 10.0 | respectée. La valeur se situe exactement à la limite. |
| D10 | Un satellite en orbite basse est désorbité dès que possible et au plus tard cinq ans après la fin de sa vie opérationnelle. | 3.49 | respectée. Calculé : durée de vie orbitale de 3.99 ans d'après gencube.analysis (cas d'activité solaire low, le plus long), moins une vie opérationnelle de 0.5 ans. |
| D11 | Probabilité de réussite de l'élimination d'au moins 90 % par satellite ; 99 % est encouragé. |  | ne peut pas être vérifiée. Compléter `inputs.debris.disposal_reliability`. |
| D13 | Les satellites en orbite moyenne et en orbite très elliptique conservent pour l'instant la règle des 25 ans. |  | sans objet |
| D15 | Un satellite non géostationnaire dont l'apogée dépasse 600 km dispose d'une propulsion active pour l'évitement et la désorbitation. | 450.0 | sans objet. Apogée égal ou inférieur à 600.0 km. |
| D16 | Une propulsion redondante n'est pas exigée. |  | pour information |
| D14 | Un satellite déployé au-dessus des altitudes des missions habitées démontre une capacité de manœuvre d'évitement, quelle que soit la technologie. |  | ne peut pas être vérifiée. Compléter `inputs.debris.avoidance_capability`. |
| D1 | Évaluation de l'environnement orbital : dénombrer les satellites prévus et en service à moins de 30 km de l'orbite proposée, cerner les risques de collision et les mesures de coordination, et nommer l'outil utilisé. Un lancement partagé évalue l'orbite attendue et met l'évaluation à jour si l'orbite finale diffère. |  | ne peut pas être vérifiée. Compléter `inputs.debris.objects_within_30km`, `inputs.debris.tool`. |
| D6 | Probabilité de collision par satellite inférieure à 0,001 pour les objets de plus de 10 cm. |  | ne peut pas être vérifiée. Compléter `inputs.debris.collision_probability_large`. |
| D7 | Probabilité de collision par satellite inférieure à 0,01 pour les débris plus petits ; hypothèses et outils documentés. NASA DAS est accepté. |  | ne peut pas être vérifiée. Compléter `inputs.debris.collision_probability_small`. |
| D8 | Décrire les procédures de conjonction et les seuils d'intervention pour la vie opérationnelle et la phase de désorbitation ; un satellite sans propulsion décrit des mesures de rechange. |  | ne peut pas être vérifiée. Compléter `organisation.conjunction_procedures`, `inputs.debris.alternative_measures`. |
| D4-D5 | Condition de licence : s'inscrire auprès d'un service de connaissance de la situation spatiale et maintenir l'inscription ; tenir à jour les éphémérides et les coordonnées ; répondre aux alertes de conjonction ; désigner une personne joignable en tout temps. ISDE ne nomme aucun fournisseur. |  | ne peut pas être vérifiée. Compléter `organisation.ssa.provider`, `organisation.contacts.operations_24_7.name`. |
| D3 | Un plan mis à jour est requis lorsque le rapport surface sur masse, une orbite hors des tolérances de l'UIT ou le comportement opérationnel modifie le risque. |  | pour information |
| D18-D19 | Les exigences de la demande ont pris effet à la publication. Les conditions actualisées sur les débris ne visent que les satellites lancés deux ans ou plus après la publication (avril 2028 environ). | 2029-06-15 | pour information. La date de lancement tombe dans la période où les conditions actualisées s'appliquent. |
| D20 | Dérogations au cas par cas selon la CPC-2-6-02, art. 5.1.9 ; les projets déjà en cours peuvent en demander. |  | pour information |

## Points ouverts

- Les conditions de licence (N2) ont été résumées dans la recherche comme exigeant une « rentrée contrôlée » dans les cinq ans, alors que la décision parle de désorbitation. Un CubeSat rentre de façon non contrôlée. Lire le libellé de N2 avant d'énoncer l'exigence.
- Aucun seuil de risque pour les personnes ni règle de passivation n'ont été trouvés dans le texte de la décision consulté. Le Règlement de la LSTS demande la probabilité de perte de vie et les débris survivants.
