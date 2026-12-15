# Carte mère de banc d'essai `gc-bench-mb` : exigences et conception

État : **non fabriquée, non vérifiée, pas pour le vol**. Un outil de banc sur papier ; il ne va jamais dans un engin spatial. Source de référence : `hardware/electrical/boards/gc-bench-mb.yaml`. Licence : CERN-OHL-P-2.0.

## But

Des cartes de fabricants différents placent des signaux différents sur les mêmes broches d'empilement. Le banc donne à chaque carte un connecteur H1/H2 complet qui lui est propre, sans rien de partagé par défaut : la carte peut être mesurée, alimentée seule sous limite de courant, puis reliée au noyau GC-A une ligne à la fois. Une correspondance de broches validée sur le banc devient le fichier de montage d'adaptateur de cette carte.

## Exigences

| Id | Exigence | Réponse de la conception | Vérification |
|---|---|---|---|
| B-01 | Six emplacements, chacun une embase H1/H2 complète de 2 x 52 broches sur le gabarit de trous du profil | `JS1` à `JS6`, embases traversantes ; quatre pastilles isolées d'entretoise M3 par emplacement | `mechanical` |
| B-02 | Les emplacements ne partagent rien, liaisons retirées | aucun cuivre entre emplacements ; toute connexion à l'épine dorsale passe par une liaison amovible | `slot_isolation` |
| B-03 | Le noyau GC-A est distribué entre emplacements par des liaisons amovibles | seize liaisons `CJn.<broche>` par emplacement, une par broche du noyau, ouvertes à la livraison | `bench_core_bus`, `bench_default_isolated` |
| B-04 | Chaque broche de chaque emplacement arrive sur un champ de brassage | `PFn` : 104 picots par emplacement, un par broche, noyau compris | `non_core_open` |
| B-05 | Toute broche peut être brassée vers une fonction de l'épine dorsale ou vers une dérivation | picots d'épine dorsale `PBB` (CAN A et B, I2C A et B, arrêt, 0 V) ; seize voies de dérivation `PBK` vers les bornes `JBK` | liste d'interconnexions |
| B-06 | Par emplacement, un commutateur à limite de courant et une mesure de courant sur VBAT, 5 V et 3,3 V | `Un_VBAT`, `Un_P5V`, `Un_P3V3` avec les résistances de mesure `RSn_*` et un moniteur à trois voies `Un_MON` | `power_pin_current`, essais |
| B-07 | Un cordon de brassage ne peut pas atteindre une alimentation non limitée | les rails sont absents de `PBB` ; les seuls picots d'alimentation sont `PRn`, derrière les commutateurs de l'emplacement | essai `test_bench_slots` |
| B-08 | Points de test des bus | `TPB` : chaque ligne de bus, les trois rails, trois boucles 0 V, le châssis | liste d'interconnexions |
| B-09 | Deux terminaisons au choix par bus CAN, un jeu de résistances de tirage au choix par bus I2C | `RT_A1`, `RT_A2`, `RT_B1`, `RT_B2` ; `RP_A_*`, `RP_B_*` ; chacun derrière des liaisons, hors circuit à la livraison | `bus_rules` |
| B-10 | Un seul point de référence de masse avec tresse de châssis | liaison `GRP` entre 0 V et châssis, goujon `J_GRP` ; aucun autre trajet | `ground_reference` |
| B-11 | Les trous de fixation d'un emplacement flottent tant que la carte n'a pas été mesurée | par emplacement : réseau de trous `Sn_MH`, point de test, liaison directe `MHLn` et liaison RC `MHRn` vers le châssis, ouvertes à la livraison | `ground_reference` |
| B-12 | Les interrupteurs d'inhibition du banc sont câblés par harnais seulement | les interrupteurs `SW_RBF`, `SW_SEP1`, `SW_SEP2` n'atteignent que le connecteur `J_INH` : ni broche d'emplacement, ni picot, ni liaison | `no_inhibit_routing` |
| B-13 | Aucune liaison posée par erreur ne relie deux réseaux d'alimentation | aucune liaison ne relie deux rails différents ; le choix d'un rail se fait par cordon depuis des picots limités | `single_link_power_short`, `two_link_rule` |
| B-14 | Sert les deux profils | les emplacements portent les broches communes ; le CAN B et la ligne d'arrêt de GC-B existent comme réseaux d'épine dorsale accessibles par brassage | vérifications lancées pour GC-A et GC-B |

## Description de la conception

**Emplacements.** Chaque emplacement est une paire d'embases traversantes 2 x 26 à la position du profil (H1-1 à x = 13,97 mm, y = 83,185 mm depuis l'origine de l'emplacement ; pas de 2,54 mm ; H2 du côté du bord). Les origines suivent une grille de 125 mm sur 160 mm sur une carte de 395 mm sur 330 mm, trois emplacements sur deux. Le champ de brassage d'un emplacement reprend la disposition des broches 20,32 mm au-delà de l'embase : picot et broche sont reliés par une piste courte et droite.

**Liaisons du noyau.** Les broches de signal du noyau passent par une liaison vers le réseau de l'épine dorsale. Les broches de rail passent par une liaison vers le rail propre à l'emplacement, placé derrière son commutateur. Les broches de masse passent par des liaisons vers le 0 V. Les seize liaisons retirées, l'emplacement est électriquement seul, masses comprises, ce qu'exigent les premières mesures.

**Trajet d'alimentation.** Bornes d'alimentation du banc, puis fusible, protection contre l'inversion et écrêteur, puis une liaison d'alimentation par rail d'épine dorsale (`FEED.*`, ouverte à la livraison). Du rail à un emplacement : commutateur à limite réglable, verrouillage en surtension et blocage du courant inverse, puis résistance de mesure de 10 milliohms. Un emplacement qui alimente un rail (un système d'alimentation en essai) emploie la liaison de contournement `SRCn.<rail>` ; il est alors hors de sa propre limite, et les autres restent limités.

**Moniteurs.** Un moniteur à trois voies par emplacement, sur un bus de mesure distinct des bus de l'engin et alimenté par l'hôte du banc via `J_MON`.

**Masse.** Le 0 V ne rejoint le châssis qu'en `GRP`. Ouvrir `GRP` permet la mesure d'isolement d'une configuration montée. Les entretoises sont sur des pastilles isolées : une carte dont les trous sont reliés directement à son 0 V ne crée pas de second trajet.

**Inhibitions.** Les trois interrupteurs tiennent lieu de broche à retirer avant le vol et de deux interrupteurs de séparation. Leurs pôles arrivent sur `J_INH`. Un harnais les amène au connecteur d'interrupteurs du système d'alimentation en essai. Le banc n'a aucun cuivre entre eux et le reste, et le vérificateur refuse une description qui en ajoute.

## Risques et réponses

| Risque (notes de recherche 10 et 11) | Réponse sur le banc |
|---|---|
| Classe du bus batterie sur les broches de batterie | ces broches ne se relient que par les liaisons d'emplacement ; verrouillage du commutateur réglé sur la classe du profil ; limite de 3 A |
| Rails d'alimentation sur des broches utilisateur | toute broche hors noyau est ouverte ; un rail n'y arrive que par un cordon depuis des picots limités |
| Logique 3,3 V et 5 V | mesurée avant de brasser une ligne sur un bus (procédure) |
| Résistances de tirage I2C | un jeu au choix par bus, vers le 3,3 V ; celles des cartes sont comptées d'abord |
| I2C multi-maître | ne relève pas du matériel ; pas de réponse ici |
| Terminaison CAN | deux terminaisons divisées au choix par bus ; contrôle des 60 ohms hors tension |
| Sens des liaisons UART | lignes brassées une à une, droites ou croisées |
| Inhibitions de lancement | par harnais seulement, par construction |
| Réalimentation par les entrées | commutateur à blocage inverse par rail ; liaisons de signal amovibles broche par broche |
| Broches de masse supplémentaires | ouvertes comme toute broche hors noyau ; masses du noyau par liaisons |
| Entrée de charge | ouverte comme toute broche hors noyau |
| Masse des trous de fixation | pastilles isolées, mesure, puis liaison au choix |
| Surintensité, inversion de polarité, décharges électrostatiques | commutateur et moniteur d'emplacement ; fusible et protection d'entrée ; écrêteurs de bus et prise de bracelet |

## Questions ouvertes

- La profondeur d'insertion de l'embase au catalogue est de 3,68 à 6,35 mm. Une carte à queues longues entre plus loin ; l'emplacement demande une hauteur d'entretoise ou un type d'embase plus haut, à fixer d'après des cartes mesurées.
- Commutateur d'alimentation : variante (verrouillage ou relance), résistances de limite et de verrouillage par rail et par classe de batterie. Pas encore dans la liste d'interconnexions.
- Six moniteurs pour un composant à quatre adresses : deux bus de mesure ou un multiplexeur.
- Références des résistances de mesure, liaisons de puissance, écrêteurs, bornes et interrupteurs.
- Taille de carte (395 mm sur 330 mm, quatre couches) face aux limites de panneau du fabricant.
