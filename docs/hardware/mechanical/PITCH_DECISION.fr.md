# Pas des cartes : aide à la décision

**Statut : décidé par le responsable le 15 décembre 2026 à 15,0 mm (enregistré dans `data/profiles/gc-a.yaml`) ; cette note est conservée comme justification. Analyse seulement ; non construit, non vérifié, pas pour le vol.** English: [PITCH_DECISION.md](PITCH_DECISION.md)

Avant la décision, le profil `GC-A` donnait trois candidats : 15, 15,24 et 16 mm. Les chiffres de chacun sont dans [PITCH_TABLE.fr.md](PITCH_TABLE.fr.md), calculés par `python -m gencube.mech --lang fr pitch` à partir de `data/mech/pitch_options.yaml`. Les valeurs de connecteurs viennent de la note de recherche 10 (sections A1.3, A2 et B1.4).

## La question de la profondeur d'insertion

Le connecteur d'empilement habituel, le Samtec ESQ-126-39-G-D, a un corps de 11,05 mm et une queue de 12,19 mm. À travers une carte de 1,6 mm, 10,59 mm de broche dépassent dessous. La longueur de broche engagée dans l'embase de la carte du dessous vaut donc 23,24 mm moins le pas : 8,24 mm à 15 mm, 8,00 mm à 15,24 mm et 7,24 mm à 16 mm. La ligne du catalogue pour l'ESQ donne une profondeur d'insertion de 3,68 à 6,35 mm. Tous les candidats la dépassent, de 1,89, 1,65 et 0,89 mm. Un pas compris entre 16,89 et 19,56 mm resterait dans la ligne, et aucune convention en usage ne s'y trouve.

Les cartes Pumpkin et ISISPACE sont vendues pour 15 mm ; le corps de l'embase accepte donc manifestement une broche plus longue que ne le dit la ligne du catalogue. C'est une déduction tirée de la pratique. Il faut la trancher avec Samtec ou en mesurant la profondeur libre de l'embase, avant d'assembler le premier empilement.

Une lecture pourrait résoudre la question. La note de recherche 10 enregistre la valeur PC/104 comme « entretoises de 0,600 pouce ». Si 15,24 mm est la longueur de l'entretoise, le pas avec une carte de 1,6 mm vaut 16,84 mm et l'engagement 6,40 mm, au maximum du catalogue. La ligne du catalogue et la norme PC/104 seraient alors cohérentes, et l'habitude CubeSat de 15 mm serait l'exception. Cette lecture est déduite ici du libellé de la note et doit être vérifiée dans la spécification PC/104.

## Ce qu'implique chaque pas

| | 15,0 mm | 15,24 mm | 16,0 mm |
|---|---|---|---|
| Utilisé par | Pumpkin, ISISPACE | PC/104, VST104 | LibreCube |
| Entretoise entre cartes | 13,4 mm | 13,64 mm | 14,4 mm |
| Engagement des broches | 8,24 mm | 8,00 mm | 7,24 mm |
| Composant le plus haut au-dessus d'une carte, avec 4 mm dessous et 0,4 mm de jeu | 9,0 mm | 9,24 mm | 10,0 mm |
| Hauteurs Pumpkin (7 mm dessus, 4 mm dessous) | admises | admises | admises |
| Hauteurs LibreCube (8,5 mm dessus, 4,5 mm dessous) | admises avec 0,4 mm de jeu | admises | admises |
| Cartes par 1U dans 92 mm de longueur d'empilement | 6 | 6 | 5 |
| Cartes par 1U avec une carte d'adaptation | 5 | 5 | 4 |
| Bande libre pour la plaque d'attache intermédiaire | 2,4 mm | 2,64 mm | 3,4 mm |

Le compte de six cartes suppose 92 mm entre les adaptateurs d'extrémité et des bouts de tiges et écrous logés dans l'épaisseur des cadres d'extrémité de la structure. Sinon, compter cinq.

## Le pas avec une carte d'adaptation insérée

Une carte d'adaptation se place entre deux cartes. La distance entre ces deux cartes est lue dans la conception matérielle électrique (`gencube hw height`) : 28,6 mm, soit un pas de 15 mm plus 13,6 mm (la note de recherche 10 donne 28 à 29 mm). Les deux entretoises de cet intervalle sont coupées pour positionner la carte d'adaptation. Elle repose avec sa barrette en appui sur l'embase du dessous, avec un engagement inférieur de 5,84 mm ; l'engagement supérieur vaut 7,24 mm, le maximum du catalogue pour l'embase de la carte d'adaptation. Deux hauteurs de corps de connecteur de ce bilan sont des estimations.

Ces chiffres reposent sur deux hauteurs de corps de connecteurs (2,5 mm pour la barrette TSM, 8,5 mm pour l'embase SSM) absentes des pages de catalogue lues. Elles sont marquées inconnues dans le fichier de données. Mesurer les deux pièces avant de couper des entretoises.

## Proposition

**15,0 mm pour la cage GC-A**, à confirmer par le responsable.

- La plupart des cartes d'empilement du commerce sont conçues pour ce pas, et ses règles de hauteur (7 mm dessus, 4 mm dessous) sont celles qu'impriment les fabricants.
- Il donne six cartes par U, ou cinq avec une carte d'adaptation.
- Une carte d'adaptation ajoute 13,6 mm à l'empilement (valeur de la conception matérielle), en appui ; l'engagement supérieur est alors au maximum du catalogue.
- Les cartes LibreCube se montent encore, avec le jeu minimal.

Ce qu'il coûte : le plus grand dépassement de la profondeur d'insertion du catalogue (1,89 mm), la plaque d'attache la plus mince (2,0 mm dans une bande de 2,4 mm), et pas de place pour une carte qui utilise les 11 mm de hauteur supérieure permis par l'ISO 17981, laquelle doit alors aller en haut de l'empilement.

L'argument pour 16 mm est l'engagement (0,89 mm de dépassement) et le millimètre de hauteur en plus, au prix d'une carte par U. Si Samtec répond que les broches ne doivent pas dépasser 6,35 mm, aucun des trois candidats n'est acceptable avec le connecteur -39 et la décision se rouvre avec 16,84 mm ou un connecteur à queue plus courte.

L'enveloppe d'empilement est calculée à 15 mm. `python -m gencube.mech envelope --write --pitch 16` la recalcule. `data/profiles/gc-a.yaml` n'est pas modifié par ce flux.
