# Vérification d'enveloppe

Mission : Engineering example 6U (eng-example-6u), référence version 0.1, 6U, profil GC-B.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

La conception consultée dans chaque enveloppe pré-analysée. Dans la grille, les tables donnent des marges ; hors de la grille, l'analyse nécessaire est nommée. Les règles citées ici sont celles consignées dans les notes de recherche et doivent être vérifiées à leur source.

| Analyse | Résultat | Dans la grille |
|---|---|---|
| Géométrie de l'orbite et des éclipses | conforme | oui |
| Production d'énergie et batterie | conforme | oui |
| Thermique : températures de puits et classes thermiques | non conforme | oui |
| Liaisons radio | analyse requise | non |
| Durée de vie orbitale et retrait de service | non conforme | oui |
| Estimation de la dose de rayonnement | non conforme | oui |
| Structure de l'empilement | analyse requise | oui |

## Géométrie de l'orbite et des éclipses

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Période orbitale | 95,65 min |  |  | conforme | calculé |
| Éclipse la plus longue | 21,66 min |  |  | conforme | calculé |
| Éclipse la plus courte | 0,00 min |  |  | conforme | calculé |
| Plus petit angle bêta en valeur absolue | 58,97 deg |  |  | conforme | calculé |
| Plus grand angle bêta en valeur absolue | 89,85 deg |  |  | conforme | calculé |

## Production d'énergie et batterie

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Production moyenne sur l'orbite le jour le moins favorable, comparée à la charge moyenne sur l'orbite avec provision | 26,31 W | 8,64 W | 204,39 % | conforme | calculé |
| Énergie tirée pendant la plus longue éclipse, charge avec provision et réchauffeur de batterie. Charge en éclipse de 9.1 W : 4.48 W de charges, 5.33 W avec provision, plus 3.78 W de réchauffeur de batterie. | 3,65 Wh |  |  | conforme | calculé |
| Profondeur de décharge pendant la plus longue éclipse | 4,74 % | 30,00 % | 25,26 % | conforme | supposé |

Reste à faire :

- La classe de tension de batterie de GC-B n'est pas arrêtée : refaire la vérification du courant de bus une fois qu'elle sera fixée.

## Thermique : températures de puits et classes thermiques

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Température du puits chaud avec incertitude | 37,26 degC |  |  | conforme | supposé |
| Température du puits froid avec incertitude | -32,77 degC |  |  | conforme | supposé |
| eps (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,40 W | 1,00 W | 0,60 W | conforme | supposé |
| eps (classe T0) : température chaude à la conductance basse | 42,60 degC | 85,00 degC | 37,40 K | conforme | supposé |
| eps (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 42.6 degC (conductance basse), 39.0 degC (haute), 37.6 degC (optimiste). | -32,77 degC | -35,00 degC | -2,77 K | marginal | supposé |
| batt : puissance de réchauffeur pour maintenir la batterie au-dessus de sa limite de charge. Dimensionné contre le puits froid avec incertitude, à la limite de rapport cyclique du réchauffeur ; 2.28 W contre le puits froid sans incertitude. | 3,78 W |  |  | conforme | supposé |
| batt (classe T3) : température chaude à la conductance basse | 37,26 degC | 45,00 degC | 2,74 K | conforme | supposé |
| obc (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,60 W | 1,00 W | 0,40 W | conforme | supposé |
| obc (classe T0) : température chaude à la conductance basse | 45,26 degC | 85,00 degC | 34,74 K | conforme | supposé |
| obc (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 45.3 degC (conductance basse), 39.9 degC (haute), 37.8 degC (optimiste). | -32,77 degC | -30,00 degC | -7,77 K | marginal | supposé |
| radio (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,55 W | 1,00 W | 0,45 W | conforme | supposé |
| radio (classe T0) : température chaude à la conductance basse | 44,62 degC | 60,00 degC | 10,38 K | conforme | supposé |
| radio (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 44.6 degC (conductance basse), 39.7 degC (haute), 37.8 degC (optimiste). | -32,77 degC | -20,00 degC | -17,77 K | non conforme | supposé |
| adcs (classe unknown). Aucune classe thermique n'est consignée pour cet équipement. |  |  |  | inconnu | calculé |
| stx (classe T2) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 1,35 W | 12,00 W | 10,65 W | conforme | supposé |
| stx (classe T2) : température chaude à la conductance basse | 39,81 degC | 70,00 degC | 25,19 K | conforme | supposé |
| stx (classe T2) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 39.8 degC (conductance basse), 37.4 degC (haute), 37.4 degC (optimiste). | -32,77 degC | -20,00 degC | -17,77 K | non conforme | supposé |
| payload (classe T2) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 1,65 W | 12,00 W | 10,35 W | conforme | supposé |
| payload (classe T2) : température chaude à la conductance basse | 40,38 degC | 40,00 degC | -5,38 K | marginal | supposé |
| payload (classe T2) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 40.4 degC (conductance basse), 37.5 degC (haute), 37.5 degC (optimiste). | -32,77 degC | -20,00 degC | -17,77 K | non conforme | supposé |
| wheels (classe T1) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 1,15 W | 4,00 W | 2,85 W | conforme | supposé |
| wheels (classe T1) : température chaude à la conductance basse | 42,69 degC | 60,00 degC | 12,31 K | conforme | supposé |
| wheels (classe T1) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 42.7 degC (conductance basse), 40.4 degC (haute), 38.2 degC (optimiste). | -32,77 degC | -20,00 degC | -17,77 K | non conforme | supposé |

Reste à faire :

- Analyse thermique multi-nœuds pour l'attitude sun_pointing : le puits à un nœud ne donne pas les températures des faces.
- Analyse thermique pour eps : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Vérification de l'étalement par plan de cuivre pour obc : un composant de plus de 0,5 W sur une carte de classe T0.
- Analyse thermique pour obc : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Vérification de l'étalement par plan de cuivre pour radio : un composant de plus de 0,5 W sur une carte de classe T0.
- Analyse thermique pour radio : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Attribuer une classe thermique à adcs.
- Analyse thermique pour stx : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Analyse thermique pour payload : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Analyse thermique pour wheels : l'enveloppe à un nœud ne permet pas de valider ses limites de température.

## Liaisons radio

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Liaison ttc, downlink, UHF : marge à l'élévation minimale | 5,23 dB | 3,00 dB | 2,23 dB | conforme | supposé |
| Liaison ttc, uplink, UHF : marge à l'élévation minimale | 23,48 dB | 3,00 dB | 20,48 dB | conforme | supposé |
| Liaison data-down, downlink, S : marge à l'élévation minimale | 17,13 dB | 3,00 dB | 14,13 dB | conforme | supposé |
| Liaison data-x, downlink, X : marge à l'élévation minimale |  |  |  | analyse requise | calculé |

Hors de la grille pour :

- link_case = X downlink (['uhf_down_yagi_x1', 'uhf_down_yagi_x4', 'uhf_up_yagi_x1', 'uhf_up_yagi_x4', 's_down_dish_2m4', 's_down_dish_3m7'])

Reste à faire :

- Analyse de liaison pour data-x (X, downlink) : aucun cas de référence dans la grille.

## Durée de vie orbitale et retrait de service

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Altitude comparée à la limite au-dessus de laquelle une propulsion active est exigée (D15). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 550,00 km | 600,00 km | 50,00 km | conforme | extrait, pas encore vérifié dans le document |
| Plus petite dimension du corps (D9). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 10,00 cm | 10,00 cm | 0,00 cm | conforme | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité faible, comparé à la limite de retrait de service (D10). Temps de décroissance : 47.5 a (activité faible), 8.4 a (moyenne), 3.0 a (forte), pour un coefficient balistique de 60.3 kg/m2. | 47,53 a | 5,00 a | -42,53 a | non conforme | supposé |
| Probabilité de réussite du retrait de service exigée (D11). La décroissance naturelle ne dépend pas du fonctionnement du satellite. Le dépôt doit tout de même justifier la valeur ; cette vérification indique seulement si le temps de décroissance respecte la limite. | 90,00 % |  |  | inconnu | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité forte, comparé à la durée de mission prévue. Un satellite qui retombe tôt n'achève pas sa mission. Temps de décroissance dans le cas d'activité moyenne : 8.4 a. | 3,01 a | 3,00 a | 0,01 a | conforme | supposé |

Reste à faire :

- Vérifier les règles de retrait de service dans le texte de la décision SMSE-009-26.
- Analyse de retrait de service : la décroissance naturelle ne respecte pas la limite dans le cas d'activité faible. Les options sont une orbite plus basse, un dispositif de traînée ou une demande de dérogation au titre de la décision.

## Estimation de la dose de rayonnement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Estimation de la dose annuelle. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 2,70 krad/a |  |  | conforme | supposé |
| Dose de mission avec marge de conception, comparée à la tolérance de tri. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 16,20 krad | 5,00 krad | -69,14 % | non conforme | supposé |

Reste à faire :

- Analyse de dose avec un outil de particules piégées et de protons solaires pour l'orbite de la mission.

## Structure de l'empilement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Empilement bus : marge de sécurité d'une tige en flexion, tiges seules | 1,12 | 0,00 | 1,12 | conforme | supposé |
| Empilement bus : marge de sécurité d'une tige en traction | 36,76 | 0,00 | 36,76 | conforme | supposé |
| Empilement bus : premier mode latéral avec entretoises | 326,40 Hz | 150,00 Hz | 176,40 Hz | marginal | supposé |
| Empilement bus : premier mode de la carte la plus lourde. Borne inférieure tirée d'une plaque sur quatre appuis d'angle ; les essais de cartes réelles ont donné de 270 à 500 Hz. | 86,00 Hz |  |  | conforme | supposé |
| Empilement bus : marge de flèche de la carte à l'enveloppe de qualification | -0,90 | 0,00 | -0,90 | analyse requise | supposé |
| Empilement avionics : marge de sécurité d'une tige en flexion, tiges seules | 13,52 | 0,00 | 13,52 | conforme | supposé |
| Empilement avionics : marge de sécurité d'une tige en traction | 153,99 | 0,00 | 153,99 | conforme | supposé |
| Empilement avionics : premier mode latéral avec entretoises | 1 422,35 Hz | 150,00 Hz | 1 272,35 Hz | conforme | supposé |
| Empilement avionics : premier mode de la carte la plus lourde. Borne inférieure tirée d'une plaque sur quatre appuis d'angle ; les essais de cartes réelles ont donné de 270 à 500 Hz. | 123,17 Hz |  |  | conforme | supposé |
| Empilement avionics : marge de flèche de la carte à l'enveloppe de qualification | -0,83 | 0,00 | -0,83 | analyse requise | supposé |

Reste à faire :

- Empilement bus : premier mode latéral à 131 Hz pour les tiges seules (326 Hz avec entretoises serrées), pour une cible de 150 Hz. Ajouter une attache intermédiaire, ou montrer par un essai modal que les entretoises travaillent avec les tiges.
- Empilement bus : la flèche de la carte dépasse l'admissible de Steinberg à l'enveloppe de qualification. Ajouter un appui central ou un raidisseur, éloigner les gros composants du centre de la carte, ou confirmer par essai.
- Empilement avionics : la flèche de la carte dépasse l'admissible de Steinberg à l'enveloppe de qualification. Ajouter un appui central ou un raidisseur, éloigner les gros composants du centre de la carte, ou confirmer par essai.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
