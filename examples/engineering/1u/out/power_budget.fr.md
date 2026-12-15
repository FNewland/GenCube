# Bilan de puissance

Mission : Engineering example 1U (eng-example-1u), référence version 0.1, 1U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Puissance consommée par chaque élément dans chaque mode, en watts, avec le niveau de confiance de chaque chiffre. La moyenne sur l'orbite pondère les modes par leur rapport cyclique.

| Repère | Élément | Survie (W) | Nominal (W) |
|---|---|---|---|
| eps | GomSpace NanoPower P31u | 0,15 · supposé | 0,15 · supposé |
| obc | SpaceLab UFSC OBDH 2.0 | 0,30 · supposé | 0,35 · supposé |
| radio | Libre Space Foundation SatNOGS COMMS | 0,40 · supposé | 0,50 · supposé |
| payload | Sensor payload | 0,00 · supposé | 0,10 · supposé |
| Total |  | 0,85 | 1,10 |
| Total avec provision |  | 1,02 | 1,32 |
| Rapport cyclique |  | 0,20 | 0,80 |

## Production et marge

| Grandeur | Valeur | Base |
|---|---|---|
| Configuration de panneaux, attitude, cas d'orbite, altitude | body, tumbling, sso-1030, 475 km | fichier d'ingénierie |
| Charge moyenne sur l'orbite | 1,05 W | table des modes |
| Charge moyenne sur l'orbite avec provision | 1,26 W | politique de marges |
| Production moyenne sur l'orbite, jour le moins favorable | 1,18 W | table d'enveloppe |
| Production moyenne sur l'orbite, moyenne annuelle | 1,19 W | table d'enveloppe |
| Production rapportée à la charge avec provision, moins un | -6,3 % | politique : au moins 20 % |
| Résultat | non conforme |  |

## Politique de marges

Chaque élément porte une provision fixée par le niveau de confiance de sa valeur. Ces chiffres sont une hypothèse de travail à confirmer par le responsable (data/envelope/inputs/margin_policy.yaml).

| Confiance | Provision |
|---|---|
| confirmé | 5 % |
| extrait, pas encore vérifié dans le document | 10 % |
| de seconde main | 10 % |
| calculé | 10 % |
| supposé | 20 % |
| inconnu | 20 % |

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
