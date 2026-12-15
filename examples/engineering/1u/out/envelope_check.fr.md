# Vérification d'enveloppe

Mission : Engineering example 1U (eng-example-1u), référence version 0.1, 1U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

La conception consultée dans chaque enveloppe pré-analysée. Dans la grille, les tables donnent des marges ; hors de la grille, l'analyse nécessaire est nommée. Les règles citées ici sont celles consignées dans les notes de recherche et doivent être vérifiées à leur source.

| Analyse | Résultat | Dans la grille |
|---|---|---|
| Géométrie de l'orbite et des éclipses | conforme | oui |
| Production d'énergie et batterie | non conforme | oui |
| Thermique : températures de puits et classes thermiques | non conforme | oui |
| Liaisons radio | conforme | oui |
| Durée de vie orbitale et retrait de service | marginal | oui |
| Estimation de la dose de rayonnement | analyse requise | oui |
| Structure de l'empilement | analyse requise | oui |

## Géométrie de l'orbite et des éclipses

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Période orbitale | 94,10 min |  |  | conforme | calculé |
| Éclipse la plus longue | 35,42 min |  |  | conforme | calculé |
| Éclipse la plus courte | 34,59 min |  |  | conforme | calculé |
| Plus petit angle bêta en valeur absolue | 15,05 deg |  |  | conforme | calculé |
| Plus grand angle bêta en valeur absolue | 25,12 deg |  |  | conforme | calculé |

## Production d'énergie et batterie

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Production moyenne sur l'orbite le jour le moins favorable, comparée à la charge moyenne sur l'orbite avec provision | 1,18 W | 1,26 W | -6,31 % | non conforme | calculé |
| Énergie tirée pendant la plus longue éclipse, charge avec provision et réchauffeur de batterie. Charge en éclipse de 6.01 W : 1.05 W de charges, 1.26 W avec provision, plus 4.75 W de réchauffeur de batterie. | 3,94 Wh |  |  | conforme | calculé |
| Profondeur de décharge pendant la plus longue éclipse | 19,71 % | 30,00 % | 10,29 % | conforme | supposé |
| Courant du bus batterie dans le mode le plus gourmand, à la tension de bus la plus basse. Deux broches de bus au courant de travail par broche du profil ; la pointe est prise à 6.0 V. | 0,18 A | 4,00 A | 2 081,82 % | conforme | supposé |

## Thermique : températures de puits et classes thermiques

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Température du puits chaud avec incertitude | 24,82 degC |  |  | conforme | supposé |
| Température du puits froid avec incertitude | -42,51 degC |  |  | conforme | supposé |
| eps : puissance de réchauffeur pour maintenir la batterie au-dessus de sa limite de charge. Dimensionné contre le puits froid avec incertitude, à la limite de rapport cyclique du réchauffeur ; 3.25 W contre le puits froid sans incertitude. | 4,75 W |  |  | conforme | supposé |
| eps (classe T3) : température chaude à la conductance basse | 26,82 degC | 45,00 degC | 13,18 K | conforme | supposé |
| obc (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,34 W | 1,00 W | 0,66 W | conforme | supposé |
| obc (classe T0) : température chaude à la conductance basse | 29,36 degC | 85,00 degC | 50,64 K | conforme | supposé |
| obc (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 29.4 degC (conductance basse), 26.3 degC (haute), 25.1 degC (optimiste). | -42,51 degC | -40,00 degC | -7,51 K | marginal | supposé |
| radio (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,48 W | 1,00 W | 0,52 W | conforme | supposé |
| radio (classe T0) : température chaude à la conductance basse | 31,22 degC | 85,00 degC | 48,78 K | conforme | supposé |
| radio (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 31.2 degC (conductance basse), 27.0 degC (haute), 25.3 degC (optimiste). | -42,51 degC | -40,00 degC | -7,51 K | marginal | supposé |
| payload (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,08 W | 1,00 W | 0,92 W | conforme | supposé |
| payload (classe T0) : température chaude à la conductance basse | 25,89 degC | 60,00 degC | 29,11 K | conforme | supposé |
| payload (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 25.9 degC (conductance basse), 25.2 degC (haute), 24.9 degC (optimiste). | -42,51 degC | -20,00 degC | -27,51 K | non conforme | supposé |

Reste à faire :

- Analyse thermique pour obc : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Analyse thermique pour radio : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Analyse thermique pour payload : l'enveloppe à un nœud ne permet pas de valider ses limites de température.

## Liaisons radio

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Liaison ttc-down, downlink, UHF : marge à l'élévation minimale | 6,16 dB | 3,00 dB | 3,16 dB | conforme | supposé |
| Liaison ttc-up, uplink, UHF : marge à l'élévation minimale | 24,41 dB | 3,00 dB | 21,41 dB | conforme | supposé |

## Durée de vie orbitale et retrait de service

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Altitude comparée à la limite au-dessus de laquelle une propulsion active est exigée (D15). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 475,00 km | 600,00 km | 125,00 km | conforme | extrait, pas encore vérifié dans le document |
| Plus petite dimension du corps (D9). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 10,00 cm | 10,00 cm | 0,00 cm | conforme | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité faible, comparé à la limite de retrait de service (D10). Temps de décroissance : 4.9 a (activité faible), 1.1 a (moyenne), 0.5 a (forte), pour un coefficient balistique de 29.9 kg/m2. | 4,90 a | 5,00 a | 0,10 a | conforme | supposé |
| Probabilité de réussite du retrait de service exigée (D11). La décroissance naturelle ne dépend pas du fonctionnement du satellite. Le dépôt doit tout de même justifier la valeur ; cette vérification indique seulement si le temps de décroissance respecte la limite. | 90,00 % |  |  | conforme | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité forte, comparé à la durée de mission prévue. Un satellite qui retombe tôt n'achève pas sa mission. Temps de décroissance dans le cas d'activité moyenne : 1.1 a. | 0,48 a | 1,00 a | -0,52 a | marginal | supposé |

Reste à faire :

- Vérifier les règles de retrait de service dans le texte de la décision SMSE-009-26.

## Estimation de la dose de rayonnement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Estimation de la dose annuelle. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 2,90 krad/a |  |  | conforme | supposé |
| Dose de mission avec marge de conception, comparée à la tolérance de tri. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 5,80 krad | 5,00 krad | -13,74 % | analyse requise | supposé |

Reste à faire :

- Analyse de dose avec un outil de particules piégées et de protons solaires pour l'orbite de la mission.

## Structure de l'empilement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Empilement main : marge de sécurité d'une tige en flexion, tiges seules | 8,23 | 0,00 | 8,23 | conforme | supposé |
| Empilement main : marge de sécurité d'une tige en traction | 130,35 | 0,00 | 130,35 | conforme | supposé |
| Empilement main : premier mode latéral avec entretoises | 854,67 Hz | 150,00 Hz | 704,67 Hz | conforme | supposé |
| Empilement main : premier mode de la carte la plus lourde. Borne inférieure tirée d'une plaque sur quatre appuis d'angle ; les essais de cartes réelles ont donné de 270 à 500 Hz. | 139,56 Hz |  |  | conforme | supposé |
| Empilement main : marge de flèche de la carte à l'enveloppe de qualification | -0,80 | 0,00 | -0,80 | analyse requise | supposé |

Reste à faire :

- Empilement main : la flèche de la carte dépasse l'admissible de Steinberg à l'enveloppe de qualification. Ajouter un appui central ou un raidisseur, éloigner les gros composants du centre de la carte, ou confirmer par essai.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
