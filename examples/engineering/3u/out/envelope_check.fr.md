# Vérification d'enveloppe

Mission : Engineering example 3U (eng-example-3u), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

La conception consultée dans chaque enveloppe pré-analysée. Dans la grille, les tables donnent des marges ; hors de la grille, l'analyse nécessaire est nommée. Les règles citées ici sont celles consignées dans les notes de recherche et doivent être vérifiées à leur source.

| Analyse | Résultat | Dans la grille |
|---|---|---|
| Géométrie de l'orbite et des éclipses | conforme | oui |
| Production d'énergie et batterie | conforme | oui |
| Thermique : températures de puits et classes thermiques | non conforme | oui |
| Liaisons radio | conforme | oui |
| Durée de vie orbitale et retrait de service | inconnu | oui |
| Estimation de la dose de rayonnement | analyse requise | oui |
| Structure de l'empilement | analyse requise | oui |

## Géométrie de l'orbite et des éclipses

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Période orbitale | 94,62 min |  |  | conforme | calculé |
| Éclipse la plus longue | 35,32 min |  |  | conforme | calculé |
| Éclipse la plus courte | 34,47 min |  |  | conforme | calculé |
| Plus petit angle bêta en valeur absolue | 15,01 deg |  |  | conforme | calculé |
| Plus grand angle bêta en valeur absolue | 25,15 deg |  |  | conforme | calculé |

## Production d'énergie et batterie

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Production moyenne sur l'orbite le jour le moins favorable, comparée à la charge moyenne sur l'orbite avec provision | 5,78 W | 3,60 W | 60,48 % | conforme | calculé |
| Énergie tirée pendant la plus longue éclipse, charge avec provision et réchauffeur de batterie. Charge en éclipse de 6.94 W : 1.9 W de charges, 2.28 W avec provision, plus 4.66 W de réchauffeur de batterie. | 4,54 Wh |  |  | conforme | calculé |
| Profondeur de décharge pendant la plus longue éclipse | 15,76 % | 30,00 % | 14,24 % | conforme | extrait, pas encore vérifié dans le document |
| Courant du bus batterie dans le mode le plus gourmand, à la tension de bus la plus basse. Deux broches de bus au courant de travail par broche du profil ; la pointe est prise à 6.0 V. | 2,63 A | 4,00 A | 51,90 % | conforme | supposé |

## Thermique : températures de puits et classes thermiques

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Température du puits chaud avec incertitude | 24,71 degC |  |  | conforme | supposé |
| Température du puits froid avec incertitude | -41,57 degC |  |  | conforme | supposé |
| eps : puissance de réchauffeur pour maintenir la batterie au-dessus de sa limite de charge. Dimensionné contre le puits froid avec incertitude, à la limite de rapport cyclique du réchauffeur ; 3.16 W contre le puits froid sans incertitude. | 4,66 W |  |  | conforme | supposé |
| eps (classe T3) : température chaude à la conductance basse | 27,38 degC | 45,00 degC | 12,62 K | conforme | supposé |
| obc (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,50 W | 1,00 W | 0,50 W | conforme | supposé |
| obc (classe T0) : température chaude à la conductance basse | 31,38 degC | 85,00 degC | 48,62 K | conforme | supposé |
| obc (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 31.4 degC (conductance basse), 26.9 degC (haute), 25.2 degC (optimiste). | -41,57 degC | -40,00 degC | -6,57 K | marginal | supposé |
| radio (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,50 W | 1,00 W | 0,50 W | conforme | supposé |
| radio (classe T0) : température chaude à la conductance basse | 31,38 degC | 85,00 degC | 48,62 K | conforme | supposé |
| radio (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 31.4 degC (conductance basse), 26.9 degC (haute), 25.2 degC (optimiste). | -41,57 degC | -40,00 degC | -6,57 K | marginal | supposé |
| mtq (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,42 W | 1,00 W | 0,58 W | conforme | supposé |
| mtq (classe T0) : température chaude à la conductance basse | 30,31 degC | 70,00 degC | 34,69 K | conforme | supposé |
| mtq (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 30.3 degC (conductance basse), 26.6 degC (haute), 25.1 degC (optimiste). | -41,57 degC | -40,00 degC | -6,57 K | marginal | supposé |
| stx (classe T2) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,95 W | 4,00 W | 3,05 W | conforme | supposé |
| stx (classe T2) : température chaude à la conductance basse | 26,49 degC | 70,00 degC | 38,51 K | conforme | supposé |
| stx (classe T2) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 26.5 degC (conductance basse), 24.8 degC (haute), 24.8 degC (optimiste). | -41,57 degC | -20,00 degC | -26,57 K | non conforme | supposé |
| payload (classe T1) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,52 W | 4,00 W | 3,48 W | conforme | supposé |
| payload (classe T1) : température chaude à la conductance basse | 27,14 degC | 40,00 degC | 7,86 K | conforme | supposé |
| payload (classe T1) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 27.1 degC (conductance basse), 26.1 degC (haute), 25.1 degC (optimiste). | -41,57 degC | -20,00 degC | -26,57 K | non conforme | supposé |

Reste à faire :

- Analyse thermique multi-nœuds pour l'attitude nadir : le puits à un nœud ne donne pas les températures des faces.
- Analyse thermique pour obc : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Analyse thermique pour radio : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Vérification de l'étalement par plan de cuivre pour mtq : un composant de plus de 0,5 W sur une carte de classe T0.
- Analyse thermique pour mtq : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Analyse thermique pour stx : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Analyse thermique pour payload : l'enveloppe à un nœud ne permet pas de valider ses limites de température.

## Liaisons radio

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Liaison ttc, downlink, UHF : marge à l'élévation minimale | 5,83 dB | 3,00 dB | 2,83 dB | conforme | supposé |
| Liaison ttc, uplink, UHF : marge à l'élévation minimale | 24,08 dB | 3,00 dB | 21,08 dB | conforme | supposé |
| Liaison data-down, downlink, S : marge à l'élévation minimale | 13,97 dB | 3,00 dB | 10,97 dB | conforme | supposé |

## Durée de vie orbitale et retrait de service

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Altitude comparée à la limite au-dessus de laquelle une propulsion active est exigée (D15). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 500,00 km | 600,00 km | 100,00 km | conforme | extrait, pas encore vérifié dans le document |
| Plus petite dimension du corps (D9). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 10,00 cm | 10,00 cm | 0,00 cm | conforme | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité faible, comparé à la limite de retrait de service (D10). Temps de décroissance : 15.9 a (activité faible), 3.3 a (moyenne), 1.3 a (forte), pour un coefficient balistique de 55.7 kg/m2. | 15,88 a | 5,00 a | -10,88 a | marginal | supposé |
| Probabilité de réussite du retrait de service exigée (D11). La décroissance naturelle ne dépend pas du fonctionnement du satellite. Le dépôt doit tout de même justifier la valeur ; cette vérification indique seulement si le temps de décroissance respecte la limite. | 90,00 % |  |  | inconnu | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité forte, comparé à la durée de mission prévue. Un satellite qui retombe tôt n'achève pas sa mission. Temps de décroissance dans le cas d'activité moyenne : 3.3 a. | 1,33 a | 2,00 a | -0,67 a | marginal | supposé |

Reste à faire :

- Vérifier les règles de retrait de service dans le texte de la décision SMSE-009-26.
- Analyse de retrait de service : la décroissance naturelle ne respecte pas la limite dans le cas d'activité faible. Les options sont une orbite plus basse, un dispositif de traînée ou une demande de dérogation au titre de la décision.

## Estimation de la dose de rayonnement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Estimation de la dose annuelle. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 2,00 krad/a |  |  | conforme | supposé |
| Dose de mission avec marge de conception, comparée à la tolérance de tri. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 8,00 krad | 5,00 krad | -37,50 % | analyse requise | supposé |

Reste à faire :

- Analyse de dose avec un outil de particules piégées et de protons solaires pour l'orbite de la mission.

## Structure de l'empilement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Empilement main : marge de sécurité d'une tige en flexion, tiges seules | 0,85 | 0,00 | 0,85 | conforme | supposé |
| Empilement main : marge de sécurité d'une tige en traction | 38,41 | 0,00 | 38,41 | conforme | supposé |
| Empilement main : premier mode latéral avec entretoises | 254,81 Hz | 150,00 Hz | 104,81 Hz | marginal | supposé |
| Empilement main : premier mode de la carte la plus lourde. Borne inférieure tirée d'une plaque sur quatre appuis d'angle ; les essais de cartes réelles ont donné de 270 à 500 Hz. | 98,68 Hz |  |  | conforme | supposé |
| Empilement main : marge de flèche de la carte à l'enveloppe de qualification | -0,88 | 0,00 | -0,88 | analyse requise | supposé |

Reste à faire :

- Empilement main : premier mode latéral à 102 Hz pour les tiges seules (255 Hz avec entretoises serrées), pour une cible de 150 Hz. Ajouter une attache intermédiaire, ou montrer par un essai modal que les entretoises travaillent avec les tiges.
- Empilement main : la flèche de la carte dépasse l'admissible de Steinberg à l'enveloppe de qualification. Ajouter un appui central ou un raidisseur, éloigner les gros composants du centre de la carte, ou confirmer par essai.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
