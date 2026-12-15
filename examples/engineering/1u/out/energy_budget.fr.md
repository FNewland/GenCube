# Bilan d'énergie

Mission : Engineering example 1U (eng-example-1u), référence version 0.1, 1U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Énergie sur une orbite et pendant la plus longue éclipse de l'année.

| Grandeur | Valeur | Base |
|---|---|---|
| Période orbitale | 94,1 min | table d'enveloppe |
| Éclipse la plus longue | 35,4 min | table d'enveloppe |
| Énergie produite par orbite, jour le moins favorable | 1,85 Wh | production multipliée par la période |
| Énergie consommée par orbite, avec provision | 1,98 Wh | charge multipliée par la période |
| Solde par orbite | -0,12 Wh |  |
| Charges en éclipse | 1,05 W | mode en éclipse : - (charge moyenne sur l'orbite si aucun mode n'est nommé) |
| Charges en éclipse, avec provision | 1,26 W | politique de marges |
| Réchauffeur de batterie en éclipse | 4,75 W | enveloppe thermique, puits froid |
| Charge en éclipse retenue ci-dessous | 6,01 W | charges avec provision plus réchauffeur |
| Énergie tirée de la batterie pendant la plus longue éclipse | 3,94 Wh | rendement de décharge 0,90 |
| Capacité de la batterie | 20,0 Wh | supposé |
| Profondeur de décharge | 19,7 % | politique : au plus 30 % |
| Résultat | conforme |  |

## Réchauffeur de batterie

Puissance de réchauffeur dimensionnée par l'enveloppe thermique contre le puits froid. Elle est comprise dans la charge en éclipse ci-dessus, et exclue de la charge moyenne sur l'orbite.

| Repère | Puissance du réchauffeur |
|---|---|
| eps | 4,75 W |

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
