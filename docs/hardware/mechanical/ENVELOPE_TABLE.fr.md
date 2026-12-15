# Enveloppe d'empilement pré-analysée

Généré par `python -m gencube.mech build` à partir des fichiers de `data/mech`. Ne pas modifier à la main.

Statut de cette sortie : conception et analyse de matériel ouvert, non construit, non vérifié, pas pour le vol.

Charges : qualification_composite (14.55 g eff.), quasi-statique 21.3 g, aléatoire à trois sigma par l'équation de Miles avec Q = 15, additionnés. Premier mode latéral visé : 150 Hz.

Coefficients de sécurité : limite élastique 1.1, rupture 1.25 (ECSS-E-HB-32-23A) ; décollement 1.1, glissement 1.1 (supposés).

Critère de référence : sans décollement (les joints restent fermés). Les colonnes « ouverture partielle » sont candidates à l'emploi après les essais sur le premier matériel.

## Bande gc-a (profil GC-A, tailles 1U, 2U, 3U)

Pas de 15.0 mm. Couple de serrage des écrous de tige 1.0 N.m, précharge au lancement de 886.3 à 2250.0 N par tige. Moment admissible par colonne 0.8538 N.m (sans décollement) ou 1.5954 N.m (ouverture partielle). Longueur d'empilement disponible : 1U 92 mm, 2U 190 mm, 3U 288 mm. Station la plus lourde : 707.0 g ; un équipement plus lourd va sur un plateau attaché. Masse d'empilement la plus élevée entre les adaptateurs d'extrémité (cas axial) : 5060.0 g.

| Cartes entre attaches | Portée (mm) | Sans décollement : par carte (g) | Sans décollement : total de la portée, réparti (g) | Sans décollement : toute la masse à mi-portée (g) | Premier mode à la limite (Hz) | Accélération de calcul (g) | Ouverture partielle : par carte (g) | Ouverture partielle : à mi-portée (g) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 15 | 413.3 | 413.3 | 413.3 | 2774.5 | 202.8 | 926.1 | 926.1 |
| 2 | 30 | 266.6 | 533.1 | 266.6 | 1212.7 | 154.9 | 449.1 | 449.1 |
| 3 | 45 | 90.8 | 272.4 | 148.2 | 910.2 | 175.7 | 179.6 | 309.3 |
| 4 | 60 | 56.8 | 227.4 | 114.1 | 636.1 | 168.2 | 133.3 | 267.6 |
| 5 | 75 | 37.6 | 188 | 99.1 | 489 | 150.1 | 89.8 | 236.8 |
| 6 | 90 | 28.9 | 173.4 | 87 | 379.7 | 134.8 | 70.6 | 212.7 |
| 8 | 120 | 16.9 | 134.8 | 67.6 | 264.1 | 116 | 43.8 | 175.8 |
| 10 | 150 | 10.4 | 104 | 52.1 | 199.7 | 103.6 | 23 | 113.7 |
| 12 | 180 | 6.5 | 77.7 | 38.9 | 159.2 | 94.8 | 8 | 47.8 |

## Bande gc-b (profil GC-B, tailles 6U, 12U)

Pas de 15.0 mm. Couple de serrage des écrous de tige 1.0 N.m, précharge au lancement de 904.8 à 2250.0 N par tige. Moment admissible par colonne 0.8716 N.m (sans décollement) ou 1.6286 N.m (ouverture partielle). Longueur d'empilement disponible : 6U 190 mm, 12U 190 mm. Station la plus lourde : 721.0 g ; un équipement plus lourd va sur un plateau attaché. Masse d'empilement la plus élevée entre les adaptateurs d'extrémité (cas axial) : 5166.0 g.

| Cartes entre attaches | Portée (mm) | Sans décollement : par carte (g) | Sans décollement : total de la portée, réparti (g) | Sans décollement : toute la masse à mi-portée (g) | Premier mode à la limite (Hz) | Accélération de calcul (g) | Ouverture partielle : par carte (g) | Ouverture partielle : à mi-portée (g) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 15 | 424.5 | 424.5 | 424.5 | 2737.9 | 201.6 | 950.9 | 950.9 |
| 2 | 30 | 271.2 | 542.4 | 271.2 | 1202.5 | 155.5 | 456.9 | 456.9 |
| 3 | 45 | 92.4 | 277.3 | 150.8 | 902.6 | 176.3 | 184.6 | 317.8 |
| 4 | 60 | 58.5 | 234.1 | 117.5 | 627.7 | 167.2 | 137 | 275 |
| 5 | 75 | 38.7 | 193.7 | 102.2 | 482.7 | 149.3 | 92.4 | 243.5 |
| 6 | 90 | 29.8 | 178.9 | 89.7 | 374.8 | 134.1 | 72.7 | 218.7 |
| 8 | 120 | 17.4 | 139.6 | 70 | 260.7 | 115.4 | 45.1 | 181 |
| 10 | 150 | 10.8 | 108.2 | 54.2 | 197.2 | 103.1 | 23 | 113.7 |
| 12 | 180 | 6.8 | 81.5 | 40.8 | 157.2 | 94.3 | 8 | 47.8 |

Lecture de la table. Une portée est la longueur d'empilement entre deux appuis (un adaptateur d'extrémité, une attache intermédiaire ou un plateau attaché). La colonne « par carte » donne la masse la plus élevée de chaque carte quand la portée contient ce nombre de cartes espacées d'un pas. La colonne « à mi-portée » donne la masse la plus élevée si elle se trouvait entièrement au milieu de la portée ; elle vaut pour toute disposition. Le joint d'entretoise dimensionne toutes les lignes des colonnes sans décollement.
