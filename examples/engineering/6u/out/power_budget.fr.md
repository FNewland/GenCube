# Bilan de puissance

Mission : Engineering example 6U (eng-example-6u), référence version 0.1, 6U, profil GC-B.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Puissance consommée par chaque élément dans chaque mode, en watts, avec le niveau de confiance de chaque chiffre. La moyenne sur l'orbite pondère les modes par leur rapport cyclique.

| Repère | Élément | Survie (W) | Veille (W) | Prise de vue (W) | Vidage (W) |
|---|---|---|---|---|---|
| eps | GomSpace NanoPower P60 Dock | 0,40 · supposé | 0,40 · supposé | 0,40 · supposé | 0,40 · supposé |
| batt | GomSpace NanoPower BP4 | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé |
| obc | EnduroSat OBC Type II (2018) | 0,60 · supposé | 0,60 · supposé | 0,60 · supposé | 0,60 · supposé |
| radio | ISISPACE TRXVU | 0,48 · extrait, pas encore vérifié dans le document | 0,48 · extrait, pas encore vérifié dans le document | 0,48 · extrait, pas encore vérifié dans le document | 1,20 · supposé |
| adcs | GomSpace NanoDock ADCS-6 | 0,50 · supposé | 1,50 · supposé | 2,50 · supposé | 2,00 · supposé |
| stx | ISISPACE TXS / TXS2 S-band transmitter | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé | 13,50 · extrait, pas encore vérifié dans le document |
| payload | Imager | 0,00 · supposé | 0,50 · supposé | 8,00 · supposé | 1,00 · supposé |
| wheels | Roues de réaction et capteurs | 0,00 · supposé | 1,00 · supposé | 2,00 · supposé | 1,50 · supposé |
| Total |  | 1,98 | 4,48 | 13,98 | 20,20 |
| Total avec provision |  | 2,33 | 5,33 | 16,73 | 22,89 |
| Rapport cyclique |  | 0,05 | 0,70 | 0,15 | 0,10 |

## Production et marge

| Grandeur | Valeur | Base |
|---|---|---|
| Configuration de panneaux, attitude, cas d'orbite, altitude | deployable, sun_pointing, sso-0600, 550 km | fichier d'ingénierie |
| Charge moyenne sur l'orbite | 7,35 W | table des modes |
| Charge moyenne sur l'orbite avec provision | 8,64 W | politique de marges |
| Production moyenne sur l'orbite, jour le moins favorable | 26,31 W | table d'enveloppe |
| Production moyenne sur l'orbite, moyenne annuelle | 32,43 W | table d'enveloppe |
| Production rapportée à la charge avec provision, moins un | 204,4 % | politique : au moins 20 % |
| Résultat | conforme |  |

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
