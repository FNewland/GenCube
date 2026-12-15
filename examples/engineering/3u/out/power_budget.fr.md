# Bilan de puissance

Mission : Engineering example 3U (eng-example-3u), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Puissance consommée par chaque élément dans chaque mode, en watts, avec le niveau de confiance de chaque chiffre. La moyenne sur l'orbite pondère les modes par leur rapport cyclique.

| Repère | Élément | Survie (W) | Veille (W) | Prise de vue (W) | Vidage (W) |
|---|---|---|---|---|---|
| eps | ISISPACE ICEPS2 / iEPS (compact EPS) | 0,20 · supposé | 0,20 · supposé | 0,20 · supposé | 0,20 · supposé |
| obc | AcubeSAT (SpaceDot) OBC/ADCS board | 0,50 · supposé | 0,50 · supposé | 0,50 · supposé | 0,50 · supposé |
| radio | Libre Space Foundation SatNOGS COMMS | 0,50 · supposé | 0,50 · supposé | 0,50 · supposé | 0,50 · supposé |
| mtq | ISISPACE iMTQ v2 | 0,20 · supposé | 0,40 · supposé | 0,60 · supposé | 0,60 · supposé |
| stx | ISISPACE TXS / TXS2 S-band transmitter | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé | 13,50 · extrait, pas encore vérifié dans le document |
| payload | Camera | 0,00 · supposé | 0,30 · supposé | 3,00 · supposé | 0,50 · supposé |
| Total |  | 1,40 | 1,90 | 4,80 | 15,80 |
| Total avec provision |  | 1,68 | 2,28 | 5,76 | 17,61 |
| Rapport cyclique |  | 0,05 | 0,80 | 0,08 | 0,07 |

## Production et marge

| Grandeur | Valeur | Base |
|---|---|---|
| Configuration de panneaux, attitude, cas d'orbite, altitude | deployable, nadir, sso-1030, 500 km | fichier d'ingénierie |
| Charge moyenne sur l'orbite | 3,08 W | table des modes |
| Charge moyenne sur l'orbite avec provision | 3,60 W | politique de marges |
| Production moyenne sur l'orbite, jour le moins favorable | 5,78 W | table d'enveloppe |
| Production moyenne sur l'orbite, moyenne annuelle | 6,02 W | table d'enveloppe |
| Production rapportée à la charge avec provision, moins un | 60,5 % | politique : au moins 20 % |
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
