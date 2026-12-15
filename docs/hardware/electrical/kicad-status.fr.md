# Sorties KiCad : ce qui existe et ce qui reste

État : **non fabriqué, non vérifié, pas pour le vol**. Les fichiers KiCad sont un placement sur le bon contour, avec les réseaux affectés. Ce n'est pas un routage fini. Aucune conformité aux règles de conception ni aucun contrôle des règles électriques n'est revendiqué.

## Ce qui a été généré

`python -m gencube.hw generate` écrit, par carte, sous `hardware/electrical/generated/<carte>/` :

| Fichier | Contenu |
|---|---|
| `<carte>.net` | liste d'interconnexions au format d'expressions de KiCad, un composant par connecteur, position de liaison et pièce |
| `<carte>.nets.csv`, `<carte>.links.csv` | chaque réseau avec ses pastilles ; chaque position de liaison avec son repère, ses extrémités, son état de livraison et son courant |
| `<carte>.bom.csv` | nomenclature avec références candidates et état |
| `<carte>.drawing.en.svg`, `.fr.svg` | dessin coté : contour, trous avec coordonnées, position du connecteur d'empilement, connecteurs de harnais, champs de liaisons par face |
| `kicad/<carte>.kicad_pcb`, `.kicad_pro` | fichier de carte au format KiCad 7 (version 20221018) : contour sur Edge.Cuts, trous, chaque empreinte placée, chaque pastille sur son réseau, ni pistes ni zones |

Sur une carte vierge le contour mesure 90,17 mm sur 95,89 mm, les trous sont en (5,08 ; 5,08), (85,09 ; 5,08), (8,89 ; 90,805) et (82,55 ; 90,805), de 3,2 mm, et la pastille H1-1 est en (13,97 ; 83,185), H2 du côté du bord. Un essai relit ces valeurs dans le fichier généré. L'ordre des broches sur les pastilles a été lu dans le gabarit de carte libre que cite le profil et reste à confirmer sur une carte achetée.

## Ce qui a été lancé

KiCad 7.0.11 a été installé sur la machine de construction à partir des paquets de la distribution. KiCad 8 et 9 n'y étaient pas disponibles ; ils ouvrent les fichiers de la version 7, ce qui n'a pas été essayé ici. `python -m gencube.hw --lang fr kicad-check` charge chaque carte dans le module `pcbnew` de KiCad, lance son rapport de règles de conception et exporte une image des couches avec `kicad-cli`. Le compte rendu est `hardware/electrical/generated/KICAD_TOOL_RUN.md`.

| Carte | Se charge dans KiCad 7.0.11 | Empreintes | Pastilles | Réseaux |
|---|---|---|---|---|
| `gc-bench-mb` | oui | 247 | 1 866 | 730 |
| `gc-blank-load` | oui | 1 866 | 3 951 | 565 |
| `gc-blank-computer` | oui | 1 894 | 4 009 | 567 |
| `gc-blank-power` | oui | 2 726 | 5 665 | 1 462 |

Le rapport de règles de conception a été lancé pour constater que les fichiers sont bien formés. Il énumère plusieurs centaines de points sur chaque carte : pastilles non reliées (rien n'est routé ; le rapport cesse de compter à 499), empreintes sans bibliothèque, tailles de texte et sérigraphie sur le cuivre. C'est l'état attendu d'un placement, et ce n'est pas une conformité. Les erreurs d'isolement et d'espacement de trous que le premier passage montrait sur le banc (deux connecteurs placés l'un sur l'autre) ont été corrigées dans la description. Aucun fichier de schéma n'existe : aucun contrôle des règles électriques n'a donc pu être lancé.

## Ce qui reste à faire dans KiCad

1. **Schémas.** En dessiner un par carte à partir de `<carte>.net`, ou importer la liste d'interconnexions dans la carte et rétro-annoter. Les matrices de liaisons se dessinent au mieux en feuilles hiérarchiques. Lancer ensuite le contrôle des règles électriques.
2. **Empreintes réelles.** Chaque empreinte est provisoire, avec une pastille au centre de chaque contact. Les remplacer par les empreintes des fabricants : d'abord les deux connecteurs d'empilement CMS, dont la largeur des pattes décide si la construction en surface est possible.
3. **Composants annexes du banc.** Ajouter ce que la description omet : résistances de limite et de verrouillage, condensateurs de découplage et interrupteurs de validation des commutateurs d'alimentation ; sélection d'adresse des moniteurs ; découplage.
4. **Empilage et règles.** Six couches sur les cartes vierges (plans pour le 0 V et les trois rails), quatre sur le banc ; classes de réseaux pour les trajets de 0,5 A, 1 A, 2 A et 4 A ; la zone interdite de 6,4 mm autour des trous et le retrait de 1,27 mm du bord en zones de règles.
5. **Placement des champs de liaisons.** La grille générée montre que les positions tiennent. Un vrai placement regroupe les positions de chaque broche près de celle-ci et laisse des couloirs de routage. Sur la carte d'alimentation la face inférieure est pleine à 90 % sur la grille simple : le champ doit être réduit ou passer sur une carte en sandwich.
6. **Routage, zones, sérigraphie.** Marquer chaque position de liaison de son repère ; le rapport de montage nomme les positions par leur identifiant, et `<carte>.links.csv` donne le repère de chaque identifiant.
7. **Contrôle des règles de conception avec les règles du fabricant de circuits**, puis comparaison de la liste d'interconnexions du routage avec `<carte>.net`.
8. **Fichiers de fabrication** et essai de continuité du premier exemplaire d'après `<carte>.nets.csv`.
