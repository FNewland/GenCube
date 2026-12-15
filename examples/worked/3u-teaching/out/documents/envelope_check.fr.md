# Vérification d'enveloppe

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

La conception consultée dans chaque enveloppe pré-analysée. Dans la grille, les tables donnent des marges ; hors de la grille, l'analyse nécessaire est nommée. Les règles citées ici sont celles consignées dans les notes de recherche et doivent être vérifiées à leur source.

| Analyse | Résultat | Dans la grille |
|---|---|---|
| Géométrie de l'orbite et des éclipses | conforme | oui |
| Production d'énergie et batterie | non conforme | oui |
| Thermique : températures de puits et classes thermiques | non conforme | oui |
| Liaisons radio | conforme | oui |
| Durée de vie orbitale et retrait de service | marginal | oui |
| Estimation de la dose de rayonnement | conforme | oui |
| Structure de l'empilement | analyse requise | oui |

## Géométrie de l'orbite et des éclipses

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Période orbitale | 93,59 min |  |  | conforme | calculé |
| Éclipse la plus longue | 35,51 min |  |  | conforme | calculé |
| Éclipse la plus courte | 34,72 min |  |  | conforme | calculé |
| Plus petit angle bêta en valeur absolue | 15,09 deg |  |  | conforme | calculé |
| Plus grand angle bêta en valeur absolue | 25,10 deg |  |  | conforme | calculé |

## Production d'énergie et batterie

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Production moyenne sur l'orbite le jour le moins favorable, comparée à la charge moyenne sur l'orbite avec provision | 3,30 W | 3,47 W | -4,99 % | non conforme | calculé |
| Énergie tirée pendant la plus longue éclipse, charge avec provision et réchauffeur de batterie. Charge en éclipse de 6.41 W : 1.5 W de charges, 1.8 W avec provision, plus 4.61 W de réchauffeur de batterie. | 4,22 Wh |  |  | conforme | calculé |
| Profondeur de décharge pendant la plus longue éclipse | 14,65 % | 30,00 % | 15,35 % | conforme | extrait, pas encore vérifié dans le document |
| Courant du bus batterie dans le mode le plus gourmand, à la tension de bus la plus basse. Deux broches de bus au courant de travail par broche du profil ; la pointe est prise à 6.0 V. | 1,15 A | 4,00 A | 247,83 % | conforme | supposé |

## Thermique : températures de puits et classes thermiques

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Température du puits chaud avec incertitude | 24,53 degC |  |  | conforme | supposé |
| Température du puits froid avec incertitude | -41,14 degC |  |  | conforme | supposé |
| eps : puissance de réchauffeur pour maintenir la batterie au-dessus de sa limite de charge. Dimensionné contre le puits froid avec incertitude, à la limite de rapport cyclique du réchauffeur ; 3.11 W contre le puits froid sans incertitude. | 4,61 W |  |  | conforme | supposé |
| eps (classe T3) : température chaude à la conductance basse | 28,53 degC | 45,00 degC | 11,47 K | conforme | supposé |
| obc (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,80 W | 1,00 W | 0,20 W | conforme | supposé |
| obc (classe T0) : température chaude à la conductance basse | 35,13 degC | 85,00 degC | 44,87 K | conforme | supposé |
| obc (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 35.1 degC (conductance basse), 28.1 degC (haute), 25.3 degC (optimiste). | -41,14 degC | -40,00 degC | -6,14 K | marginal | supposé |
| mtq (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,58 W | 1,00 W | 0,42 W | conforme | supposé |
| mtq (classe T0) : température chaude à la conductance basse | 32,26 degC | 70,00 degC | 32,74 K | conforme | supposé |
| mtq (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 32.3 degC (conductance basse), 27.1 degC (haute), 25.1 degC (optimiste). | -41,14 degC | -40,00 degC | -6,14 K | marginal | supposé |
| radio (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,77 W | 1,00 W | 0,23 W | conforme | supposé |
| radio (classe T0) : température chaude à la conductance basse | 34,80 degC | 85,00 degC | 45,20 K | conforme | supposé |
| radio (classe T0) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 34.8 degC (conductance basse), 28.0 degC (haute), 25.3 degC (optimiste). | -41,14 degC | -40,00 degC | -6,14 K | marginal | supposé |
| sun (classe unknown). Aucune classe thermique n'est consignée pour cet équipement. |  |  |  | inconnu | calculé |
| payload (classe T1) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,25 W | 4,00 W | 3,75 W | conforme | supposé |
| payload (classe T1) : température chaude à la conductance basse | 25,71 degC | 40,00 degC | 9,29 K | conforme | supposé |
| payload (classe T1) : température froide. Valeur froide prise au puits, sans compter la chaleur propre de l'équipement. Plage chaude : 25.7 degC (conductance basse), 25.2 degC (haute), 24.7 degC (optimiste). | -41,14 degC | -20,00 degC | -26,14 K | non conforme | supposé |
| adapters (classe T0) : dissipation moyenne sur l'orbite comparée à la capacité de la classe | 0,00 W | 1,00 W | 1,00 W | conforme | supposé |
| adapters (classe T0) : température chaude à la conductance basse. Aucune plage de fonctionnement n'est consignée ; prévision de 24.5 degC à la conductance basse, 24.5 degC à la conductance haute, 24.5 degC dans le cas optimiste. | 24,53 degC |  |  | inconnu | supposé |
| adapters (classe T0) : température froide. Aucune plage de fonctionnement n'est consignée ; prévision de 24.5 degC à la conductance basse, 24.5 degC à la conductance haute, 24.5 degC dans le cas optimiste. | -41,14 degC |  |  | inconnu | supposé |

Reste à faire :

- Analyse thermique multi-nœuds pour l'attitude nadir : le puits à un nœud ne donne pas les températures des faces.
- Vérification de l'étalement par plan de cuivre pour obc : un composant de plus de 0,5 W sur une carte de classe T0.
- Analyse thermique pour obc : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Vérification de l'étalement par plan de cuivre pour mtq : un composant de plus de 0,5 W sur une carte de classe T0.
- Analyse thermique pour mtq : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Vérification de l'étalement par plan de cuivre pour radio : un composant de plus de 0,5 W sur une carte de classe T0.
- Analyse thermique pour radio : l'enveloppe à un nœud ne permet pas de valider ses limites de température.
- Attribuer une classe thermique à sun.
- Analyse thermique pour payload : l'enveloppe à un nœud ne permet pas de valider ses limites de température.

## Liaisons radio

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Liaison ttc, downlink, UHF : marge à l'élévation minimale | 6,50 dB | 3,00 dB | 3,50 dB | conforme | supposé |
| Liaison ttc, uplink, UHF : marge à l'élévation minimale | 24,74 dB | 3,00 dB | 21,74 dB | conforme | supposé |
| Liaison data-down, downlink, S : marge à l'élévation minimale | 14,64 dB | 3,00 dB | 11,64 dB | conforme | supposé |

## Durée de vie orbitale et retrait de service

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Altitude comparée à la limite au-dessus de laquelle une propulsion active est exigée (D15). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 450,00 km | 600,00 km | 150,00 km | conforme | extrait, pas encore vérifié dans le document |
| Plus petite dimension du corps (D9). Règle telle que consignée dans la note de recherche 02 ; vérifier le texte de la décision. | 10,00 cm | 10,00 cm | 0,00 cm | conforme | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité faible, comparé à la limite de retrait de service (D10). Temps de décroissance : 4.0 a (activité faible), 1.0 a (moyenne), 0.5 a (forte), pour un coefficient balistique de 40.9 kg/m2. | 3,99 a | 5,00 a | 1,01 a | conforme | supposé |
| Probabilité de réussite du retrait de service exigée (D11). La décroissance naturelle ne dépend pas du fonctionnement du satellite. Le dépôt doit tout de même justifier la valeur ; cette vérification indique seulement si le temps de décroissance respecte la limite. | 90,00 % |  |  | conforme | extrait, pas encore vérifié dans le document |
| Temps de décroissance dans le cas d'activité forte, comparé à la durée de mission prévue. Un satellite qui retombe tôt n'achève pas sa mission. Temps de décroissance dans le cas d'activité moyenne : 1.0 a. | 0,45 a | 0,50 a | -0,05 a | marginal | supposé |

Reste à faire :

- Vérifier les règles de retrait de service dans le texte de la décision SMSE-009-26.

## Estimation de la dose de rayonnement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Estimation de la dose annuelle. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 1,40 krad/a |  |  | conforme | supposé |
| Dose de mission avec marge de conception, comparée à la tolérance de tri. Estimation d'ingénierie, incertaine d'un facteur trois environ dans un sens ou dans l'autre. | 1,40 krad | 5,00 krad | 257,14 % | conforme | supposé |

## Structure de l'empilement

| Vérification | Valeur | Limite | Marge | Résultat | Confiance |
|---|---|---|---|---|---|
| Empilement main : marge de sécurité d'une tige en flexion, tiges seules | 1,77 | 0,00 | 1,77 | conforme | supposé |
| Empilement main : marge de sécurité d'une tige en traction | 48,26 | 0,00 | 48,26 | conforme | supposé |
| Empilement main : premier mode latéral avec entretoises | 374,50 Hz | 150,00 Hz | 224,50 Hz | marginal | supposé |
| Empilement main : premier mode de la carte la plus lourde. Borne inférieure tirée d'une plaque sur quatre appuis d'angle ; les essais de cartes réelles ont donné de 270 à 500 Hz. | 98,68 Hz |  |  | conforme | supposé |
| Empilement main : marge de flèche de la carte à l'enveloppe de qualification | -0,88 | 0,00 | -0,88 | analyse requise | supposé |

Reste à faire :

- Empilement main : premier mode latéral à 150 Hz pour les tiges seules (374 Hz avec entretoises serrées), pour une cible de 150 Hz. Ajouter une attache intermédiaire, ou montrer par un essai modal que les entretoises travaillent avec les tiges.
- Empilement main : la flèche de la carte dépasse l'admissible de Steinberg à l'enveloppe de qualification. Ajouter un appui central ou un raidisseur, éloigner les gros composants du centre de la carte, ou confirmer par essai.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
