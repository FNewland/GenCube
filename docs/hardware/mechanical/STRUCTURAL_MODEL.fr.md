# Modèle structural d'empilement

**Statut : analyse d'une conception non construite. Non vérifiée, pas pour le vol.** Aucune pièce n'a été fabriquée ni essayée ; chaque chiffre ci-dessous est un calcul. English: [STRUCTURAL_MODEL.md](STRUCTURAL_MODEL.md)

Code : `src/gencube/mech/` (`board.py`, `beam.py`, `loads.py`, `stack.py`, `envelope.py`, `thermal.py`). Entrées : `data/mech/`. Tests : `tests/mech/`. Les mots de confiance sont ceux du schéma central et restent en anglais dans les fichiers : confirmed (confirmé), second_hand (de seconde main), derived (déduit), assumed (supposé), unknown (inconnu).

## 1. Charges et coefficients

| Entrée | Valeur | Confiance et source |
|---|---|---|
| Vibrations aléatoires | Spectre de qualification composite : 0,057 g²/Hz à 20 Hz, 0,16 de 50 à 800 Hz, 0,056 de 1350 à 2000 Hz ; 14,5 g eff., calculé à partir des points de cassure de `data/providers/platform-envelope.yaml` et donné avec une décimale | déduit ; note de recherche 03, section 4.6 (environ 14,6 dans la note) |
| Quasi-statique | 21,3 g selon tout axe | déduit ; 17 g (SpaceX, ensemble déployeur) fois 1,25. L'appliquer au niveau du CubeSat est une hypothèse de la note 03 |
| Réponse aléatoire | Équation de Miles au premier mode, trois sigma | méthode |
| Combinaison | Quasi-statique plus aléatoire à trois sigma, additionnés | supposé ; une somme quadratique est inférieure de 10 à 20 % |
| Q du mode latéral de l'empilement | 15 | supposé ; une maquette 1U a mesuré 10,5 à 18,4 (seconde main). À mesurer |
| Q d'une carte équipée | 29 | seconde main ; Cal Poly 2010 |
| Coefficient de sécurité, limite élastique | 1,1 | confirmé ; ECSS-E-HB-32-23A Rev.1, coefficients d'assemblage pour satellites, tels qu'enregistrés dans la note de recherche 10 |
| Coefficient de sécurité, rupture | 1,25 | confirmé ; même source |
| Coefficient sur le décollement et sur le glissement | 1,1 | supposé ; aucune valeur sourcée n'a été lue. Les charges sont déjà au niveau de qualification |
| Premier mode latéral visé pour l'empilement, et pour un plateau chargé | 150 Hz | supposé ; 30 % au-dessus des 115 Hz demandés à un déployeur chargé |

Les coefficients J-SSOD (1,5 en limite élastique, 2,0 en rupture) sont enregistrés pour la variante ISS ultérieure et ne sont pas utilisés ici.

## 2. Premier mode de carte

Modèle : plaque mince à bords libres, 90,17 x 95,89 x 1,6 mm, tenue aux quatre positions réelles des trous, qui ne sont pas symétriques. Résolution par la méthode de Ritz avec des polynômes de Legendre. Module du FR-4 dans le plan 22 GPa (plage 17 à 26), masse volumique 1850 kg/m³, tous deux supposés. La masse au-delà du stratifié nu (25,6 g) est répartie uniformément.

Deux appuis idéalisés encadrent l'appui réel. Les appuis ponctuels laissent la pastille libre de tourner (borne inférieure). Les pastilles encastrées tiennent la carte sur l'empreinte de 6 mm de l'entretoise (estimation haute ; elle converge lentement par le haut avec le degré des polynômes).

| Masse de la carte | Appuis ponctuels | Pastilles encastrées | Intervalle complet avec la plage de module |
|---|---|---|---|
| 25,6 g (nue) | 292 Hz | 557 Hz | 257 à 605 Hz |
| 60 g | 191 Hz | 364 Hz | 168 à 395 Hz |
| 100 g | 148 Hz | 282 Hz | 130 à 306 Hz |
| 150 g | 121 Hz | 230 Hz | 106 à 250 Hz |
| 250 g | 93 Hz | 178 Hz | 82 à 194 Hz |

Comparaison avec la note de recherche 10 : la plage publiée pour les cartes PC/104 est de 270 à 500 Hz. Une carte nue sur quatre vis a mesuré 397,5 Hz, dans les 292 à 557 Hz calculés. Une carte équipée a mesuré environ 270 Hz ; le modèle n'atteint cette valeur que jusqu'à environ 100 g avec des pastilles encastrées. Au-delà d'environ 150 g, tout l'intervalle calculé se trouve sous la plage publiée. Le modèle ignore le connecteur d'empilement, la raideur des composants et les cartes voisines, qui relèvent tous le mode ; pour les cartes lourdes, c'est donc une estimation basse. Demander au fabricant de la carte le mode mesuré.

Au mode sur appuis ponctuels, la flèche à trois sigma d'une carte de 100 g sous le spectre de qualification est d'environ 1,1 mm. La flèche admissible de Steinberg pour un composant de 25 mm au centre de la carte est de 0,31 mm (règle grossière pour 20 millions de cycles). Les composants lourds ou longs près du centre demandent un collage ou un cinquième appui, comme le conclut déjà la note 10.

Contrôles : une plaque carrée sur quatre points de coin donne 188,96 Hz contre 189,21 Hz par la forme analytique avec le paramètre 7,12 de Leissa (0,13 %). La fréquence varie comme l'inverse de la racine de la masse et comme la racine du module, à six chiffres. Les résultats aux degrés 7 et 11 concordent à 1 % près pour les appuis ponctuels.

## 3. Empilement tiges et entretoises comme poutre-colonne entre attaches

### Modèle

Quatre colonnes aux positions des trous. Une colonne est une chaîne d'entretoises en aluminium (6,0 x 3,2 mm, section 20,2 mm², moment quadratique 58,5 mm⁴) et de coins de cartes, serrée par une tige M3. Les cartes sont raides dans leur plan ; les colonnes se déforment donc ensemble et se partagent un effort latéral à parts égales. Les cartes sont bien trop souples hors de leur plan pour servir de barreaux, et les connecteurs d'empilement ne sont pas comptés ; aucun effet de cadre n'est pris en compte. Entre deux appuis, chaque colonne est une poutre articulée ; des extrémités encastrées sont disponibles comme borne optimiste (`Cage(ends="fixed")`).

Raideur en flexion d'une colonne : entretoise et stratifié de carte en série sur un pas, soit 2,22 N·m² contre 4,03 N·m² pour l'entretoise seule. Le module du FR-4 dans l'épaisseur (8 GPa) est supposé. Un facteur `joint_stiffness_factor` multiplie le résultat ; il vaut 1,0 tant que la raideur réelle du joint n'est pas mesurée. La poutre est résolue par éléments finis avec les masses des stations concentrées et la masse linéique de la cage (0,39 kg/m). Une compression axiale nette réduit la raideur à la manière habituelle d'une poutre-colonne. La précharge des tiges est équilibrée à l'intérieur de la colonne et n'a pas cet effet.

Une colonne ne transmet la flexion que par ses joints serrés. Un joint reste fermé tant que le moment est inférieur à la précharge multipliée par le rayon du noyau central de l'anneau, (ro² + ri²) / (4 ro) = 0,963 mm.

### Bilan de précharge (pas de 15 mm, empilement 1U de six cartes)

| Élément | Valeur | Confiance |
|---|---|---|
| Couple de serrage des écrous de tige | 1,0 N·m (proposition) | supposé |
| Coefficient d'écrou K dans T = K d F | 0,2 | supposé ; la ligne M4 de l'ECSS donne 0,143, donc 0,2 est du côté des faibles précharges. À mesurer |
| Précharge nominale | 1667 N, soit 55 % de la charge à la limite élastique de l'A4-80 | déduit |
| Dispersion | ± 35 % (serrage au couple, à sec) | confirmé ; NASA-STD-5020B |
| Perte par tassement | environ 200 N (3 µm à chacune des 14 interfaces) | supposé. À mesurer |
| Précharge au lancement | 886 à 2250 N | déduit |
| Variation sur ± 60 K | ± 295 N (aluminium et stratifié contre acier) | déduit de coefficients de dilatation supposés |
| Précharge en orbite | 590 à 2545 N | déduit |

### Vérifications des tiges et des filets avec les couples de la note de recherche 10

| Cas | Limite élastique de la tige | Rupture de la tige | Filet de l'écrou | Limite élastique de l'entretoise |
|---|---|---|---|---|
| 1,0 N·m, tige A4-80 | +0,22 | +0,43 | +1,37 | +0,96 |
| 1,0 N·m, tige A2-70 | -0,09 | +0,25 | +1,08 | +0,96 |
| 1,22 N·m (valeur M3 de GomSpace), tige A4-80 | 0,00 | +0,17 | +0,95 | +0,61 |
| 1,22 N·m, tige A2-70 | -0,25 | +0,03 | +0,70 | +0,61 |

Constats. Le couple M3 de GomSpace de 1,22 N·m ne laisse aucune marge à la limite élastique sur une tige A4-80 une fois la dispersion à sec appliquée, et une marge négative sur de l'A2-70 (la nuance 304 que GomSpace utilise pour ses tiges ; GomSpace donne ce couple pour les vis de structure). La proposition est de 1,0 N·m, en bas de la plage GomSpace de 0,98 à 1,47, sur une tige A4-80 commandée avec certificat. La tige filetée est souvent vendue en classe 50, qui se plastifierait. Avec la précharge du cas chaud, la marge de l'A4-80 à 1,0 N·m reste positive. Une vis M3 à 1,22 N·m dans 3,6 mm de filet en 6061-T6 (le bloc de l'attache) a une marge de filet de +0,38 ; une tige à 1,0 N·m dans l'adaptateur d'extrémité taraudé de 3 mm a +0,40. La pression de contact sous une entretoise sur la carte est de 111 MPa à la précharge maximale. Aucune valeur admissible pour le stratifié sous un serrage maintenu n'a été lue ; la tenue de la précharge est donc une mesure à faire sur le premier matériel.

Freinage : chaque extrémité de tige demande un dispositif de freinage indépendant de la précharge (NASA-STD-5020B). Les résistances des matériaux sont des valeurs de manuel marquées « assumed » dans `data/mech/materials.yaml`.

### Réponse latérale d'une portée

Pour une portée, le modèle donne le premier mode, l'accélération de calcul à ce mode, le moment de flexion par colonne, la précharge nécessaire pour garder les joints fermés et les marges. Exemple, un empilement 1U classique sans attache, cinq cartes de 100 g sur 74,6 mm : premier mode 317 Hz, accélération de calcul 125 g (34,6 g eff.), moment par colonne 1,56 N·m, précharge nécessaire 1780 N. La marge du joint est de -0,51 à la précharge minimale et de -0,06 à la précharge nominale.

Le modèle place donc un empilement ordinaire sans attache à la limite de l'ouverture unilatérale des joints sous le spectre de qualification composite quand la précharge est nominale, et au-delà quand le bilan de précharge est pris à son minimum. Des empilements de ce type passent en pratique les essais de qualification. L'écart tient aux choix prudents listés à la section 6 ; le modèle n'affirme pas que ces empilements cèdent.

Contrôles : les poutres uniformes articulées et encastrées, la masse centrale, les moments et la flèche statiques et la réduction due au flambement concordent avec leurs formes analytiques à 1e-4 ou mieux. L'équation de Miles concorde à 2 % près, sur le plateau, avec la réponse d'un oscillateur intégrée numériquement sur le spectre réel. La valeur efficace de chaque spectre par segments analytiques concorde avec l'intégration par trapèzes et avec les valeurs annoncées.

## 4. L'enveloppe pré-analysée

La table se trouve dans [ENVELOPE_TABLE.fr.md](ENVELOPE_TABLE.fr.md) et dans `data/mech/stack_envelope.yaml`. Pour la bande GC-A au pas de 15 mm :

| Cartes entre attaches | Portée | Sans décollement : par carte | Sans décollement : tout à mi-portée | Ouverture partielle : par carte | Ouverture partielle : tout à mi-portée |
|---:|---:|---:|---:|---:|---:|
| 2 | 30 mm | 267 g | 267 g | 449 g | 449 g |
| 3 | 45 mm | 91 g | 148 g | 180 g | 309 g |
| 4 | 60 mm | 57 g | 114 g | 133 g | 268 g |
| 5 | 75 mm | 38 g | 99 g | 90 g | 237 g |
| 6 | 90 mm | 29 g | 87 g | 71 g | 213 g |

Station la plus lourde : 707 g, fixée par le glissement des coins serrés à l'accélération latérale la plus défavorable (186 g à 800 Hz) ; un équipement plus lourd va sur un plateau attaché. Masse d'empilement la plus élevée entre les adaptateurs d'extrémité d'après le cas axial : 5,06 kg, qui ne dimensionne jamais. La bande GC-B (empilements courts dans les baies 6U et 12U) utilise la même cage et a presque les mêmes chiffres.

Deux critères de joint sont tabulés.

- **Sans décollement** (critère de référence) : chaque joint reste fermé à la plus petite précharge de lancement sous la charge de calcul multipliée par 1,1. Moment admissible par colonne 0,85 N·m.
- **Ouverture partielle** (pas de référence) : un côté d'un joint peut s'ouvrir. La contrainte de contact maximale, tirée de l'équilibre d'une section qui ne reprend aucune traction, reste sous l'admissible à la limite élastique aux deux extrêmes de précharge, et la résultante reste à moins de 0,6 fois le rayon de l'entretoise (plafond supposé). Moment admissible par colonne 1,60 N·m.

En clair, la table de référence demande une attache toutes les deux cartes pour des cartes jusqu'à environ 265 g, ou toutes les trois cartes jusqu'à environ 90 g. Le critère assoupli admet trois cartes de 180 g ou quatre de 130 g. Le premier mode latéral est très au-dessus de la cible de 150 Hz dans toutes les portées courtes ; c'est le joint qui dimensionne, pas la fréquence.

Contrôles : la masse tabulée a des marges positives à 98 % et négatives à 102 % dans l'analyse directe ; les limites diminuent quand la portée augmente ; la table sur disque correspond au code.

## 5. La vérification par consultation

`check_stack` prend les hauteurs et les masses des stations, la longueur d'empilement et les attaches déjà présentes. Pour chaque portée, elle calcule sous forme analytique : une borne inférieure du premier mode (Dunkerley), une borne supérieure (Rayleigh avec la déformée statique), la plus grande accélération de calcul entre les deux, et le plus grand moment par colonne par la statique. Elle compare le moment à l'admissible de la table et la fréquence en borne inférieure à la cible. Elle indique aussi la masse équivalente à mi-portée à côté de la limite tabulée.

Là où une portée ne passe pas, elle propose des attaches, chacune un demi-pas au-dessus d'une carte (l'attache se place dans l'intervalle entre deux cartes), en choisissant la position la plus haute qui fait passer la partie inférieure. Une station plus lourde que la limite de station, ou qu'aucune position d'attache ne peut sauver, est déplacée sur un plateau attaché. Un empilement plus long que la taille ne le permet, ou plus lourd que la limite axiale, est signalé. Une station sans masse enregistrée rend le résultat incomplet.

Contrôles : pour une masse à mi-portée, la consultation reproduit la table par éléments finis à 8 % près, du côté sûr. Sur 120 portées aléatoires, elle ne laisse jamais passer une portée que l'analyse directe par éléments finis refuse, ses bornes de fréquence contiennent la valeur par éléments finis, et son moment n'est jamais plus petit.

## 6. Pourquoi l'enveloppe est prudente

Chacun de ces points réduit la table, et chacun est un choix à revoir avec des données d'essai :

1. Précharge minimale : nominale moins 35 % de dispersion moins le tassement.
2. Spectre de qualification complet avec Q = 15 au mode de l'empilement, trois sigma, ajouté à 21,3 g.
3. Extrémités articulées à chaque appui.
4. Aucune aide des connecteurs d'empilement ni de la flexion des cartes.
5. Assouplissement du joint par le stratifié, avec un module dans l'épaisseur supposé.
6. Aucune ouverture unilatérale d'un joint.

## 7. Conductance thermique de l'attache comme équerre T1

Par coin de carte, en série : joint carte-entretoise, 7,2 mm d'entretoise (0,47 W/K), joint entretoise-attache, 12 mm de plaque d'attache de 8 x 2 mm (0,22 W/K), joint vissé bloc-paroi. Quatre coins en parallèle.

| Cas | Conductance | Puissance pour une élévation de 20 K |
|---|---|---|
| Joint d'entretoise mesuré (0,0125 W/K par entretoise, TU Delft, seconde main) et joint vissé sur surface mince | 0,042 W/K | 0,8 W |
| Valeur de manuel pour une vis à chaque joint (0,26 W/K, M3 assimilé à 4-40) | 0,22 W/K | 4,4 W |
| Conduction seule, joints parfaits (cas limite) | 0,61 W/K | 12 W |

La capacité de 4 W de la classe T1 dans la note de recherche 11 n'est atteinte qu'en haut de la plage. Contrôles : la méthode reproduit l'équerre de la note 11 (0,137 W/K) et la valeur d'entretoise de la note (0,226 W/K pour 15 mm) ; les joints ne font que réduire le résultat.

## 8. Mesures à faire sur le premier matériel

1. **Conductance du joint d'empilement** sous vide pour l'entretoise, le traitement et le couple retenus. Elle décide si l'attache compte comme chemin T1 et fixe la capacité T0.
2. **Raideur du joint d'empilement** : raideur en flexion d'une colonne serrée d'entretoises et de cartes, pour remplacer `joint_stiffness_factor = 1.0` et le module supposé du stratifié.
3. Coefficient d'écrou et dispersion de précharge pour la tige, l'écrou et le freinage retenus ; tenue de la précharge après tassement et après cyclage thermique.
4. Q et premier mode latéral d'un empilement chargé avec et sans attache, par balayage sinus à bas niveau ; degré d'encastrement aux adaptateurs d'extrémité.
5. Début d'ouverture des joints en fonction de l'effort latéral, pour décider si les colonnes « ouverture partielle » peuvent devenir la table de référence.
6. Profondeur libre de l'embase ESQ (voir le document sur le pas) et les deux hauteurs de corps des connecteurs de la carte d'adaptation.
7. Résistance de liaison de chaque joint du chemin de liaison électrique.
8. Masse de chaque pièce usinée.

## 9. Non modélisé

Les chocs ; la fatigue ; la structure elle-même (nervures, cadres, rails) et le déployeur ; le sinus comme cas séparé (5 g jusqu'à 125 Hz, inférieur aux charges utilisées) ; la résistance de la plaque d'attache, du plateau et de l'adaptateur d'extrémité sous leurs réactions (dimensions choisies par jugement, seul le premier mode du plateau est calculé) ; les cartes montées sur rondelles épaulées isolantes ; les déformations thermiques.
