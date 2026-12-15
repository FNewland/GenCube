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
| Charge en éclipse | 1,05 W | mode en éclipse : - (charge moyenne sur l'orbite si aucun mode n'est nommé) |
| Énergie tirée de la batterie pendant la plus longue éclipse | 0,69 Wh | rendement de décharge 0,90 |
| Capacité de la batterie | 20,0 Wh | supposé |
| Profondeur de décharge | 3,4 % | politique : au plus 30 % |
| Résultat | conforme |  |

## Réchauffeur de batterie

Puissance de réchauffeur dimensionnée par l'enveloppe thermique contre le puits froid. Elle ne fait pas partie de la charge ci-dessus : l'ajouter à la charge en éclipse pour le cas froid.

| Repère | Puissance du réchauffeur |
|---|---|
| eps | 4,75 W |

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
