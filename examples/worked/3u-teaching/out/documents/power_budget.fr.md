# Bilan de puissance

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Puissance consommée par chaque élément dans chaque mode, en watts, avec le niveau de confiance de chaque chiffre. La moyenne sur l'orbite pondère les modes par leur rapport cyclique.

| Repère | Élément | Survie (W) | Nominal (W) | Prise de vue (W) | Vidage (W) |
|---|---|---|---|---|---|
| eps | ISISPACE ICEPS2 / iEPS (compact EPS) | 0,30 · supposé | 0,30 · supposé | 0,30 · supposé | 0,30 · supposé |
| obc | AcubeSAT (SpaceDot) OBC/ADCS board | 0,50 · supposé | 0,80 · supposé | 0,90 · supposé | 0,80 · supposé |
| mtq | ISISPACE iMTQ v2 | 0,20 · supposé | 0,60 · supposé | 0,60 · supposé | 0,60 · supposé |
| radio | Libre Space Foundation SatNOGS COMMS | 0,30 · supposé | 0,30 · supposé | 0,30 · supposé | 5,00 · supposé |
| sun | SolarMEMS nanoSSOC-D60 | 0,20 · supposé | 0,20 · supposé | 0,20 · supposé | 0,20 · supposé |
| antenna | ISISPACE AntS deployable antenna system | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé |
| payload | Camera | 0,00 · supposé | 0,00 · supposé | 2,50 · supposé | 0,00 · supposé |
| adapters | Adaptateurs dans l'empilement | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé | 0,00 · supposé |
| Total |  | 1,50 | 2,20 | 4,80 | 6,90 |
| Total avec provision |  | 1,80 | 2,64 | 5,76 | 8,28 |
| Rapport cyclique |  | 0,05 | 0,75 | 0,10 | 0,10 |

## Production et marge

| Grandeur | Valeur | Base |
|---|---|---|
| Configuration de panneaux, attitude, cas d'orbite, altitude | body, nadir, sso-1030, 450 km | fichier d'ingénierie |
| Charge moyenne sur l'orbite | 2,90 W | table des modes |
| Charge moyenne sur l'orbite avec provision | 3,47 W | politique de marges |
| Production moyenne sur l'orbite, jour le moins favorable | 3,30 W | table d'enveloppe |
| Production moyenne sur l'orbite, moyenne annuelle | 3,62 W | table d'enveloppe |
| Production rapportée à la charge avec provision, moins un | -5,0 % | politique : au moins 20 % |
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
