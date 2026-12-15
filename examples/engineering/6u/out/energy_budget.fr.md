# Bilan d'énergie

Mission : Engineering example 6U (eng-example-6u), référence version 0.1, 6U, profil GC-B.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Énergie sur une orbite et pendant la plus longue éclipse de l'année.

| Grandeur | Valeur | Base |
|---|---|---|
| Période orbitale | 95,7 min | table d'enveloppe |
| Éclipse la plus longue | 21,7 min | table d'enveloppe |
| Énergie produite par orbite, jour le moins favorable | 41,95 Wh | production multipliée par la période |
| Énergie consommée par orbite, avec provision | 13,78 Wh | charge multipliée par la période |
| Solde par orbite | 28,17 Wh |  |
| Charges en éclipse | 4,48 W | mode en éclipse : idle (charge moyenne sur l'orbite si aucun mode n'est nommé) |
| Charges en éclipse, avec provision | 5,33 W | politique de marges |
| Réchauffeur de batterie en éclipse | 3,78 W | enveloppe thermique, puits froid |
| Charge en éclipse retenue ci-dessous | 9,10 W | charges avec provision plus réchauffeur |
| Énergie tirée de la batterie pendant la plus longue éclipse | 3,65 Wh | rendement de décharge 0,90 |
| Capacité de la batterie | 77,0 Wh | supposé |
| Profondeur de décharge | 4,7 % | politique : au plus 30 % |
| Résultat | conforme |  |

## Réchauffeur de batterie

Puissance de réchauffeur dimensionnée par l'enveloppe thermique contre le puits froid. Elle est comprise dans la charge en éclipse ci-dessus, et exclue de la charge moyenne sur l'orbite.

| Repère | Puissance du réchauffeur |
|---|---|
| batt | 3,78 W |

La classe de tension de batterie du profil GC-B n'est pas arrêtée. Les chiffres sont en wattheures et valent pour toute classe ; le courant de bus devra être vérifié une fois la classe fixée.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
