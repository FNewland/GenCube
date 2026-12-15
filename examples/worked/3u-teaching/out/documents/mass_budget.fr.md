# Bilan de masse

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Masse de chaque élément avec le niveau de confiance de sa valeur. Un élément dont personne n'a fourni la masse est indiqué comme inconnu et laisse le total incomplet.

| Repère | Élément | Qté | Masse unitaire (g) | Confiance | Provision | Masse avec provision (g) |
|---|---|---|---|---|---|---|
| eps | ISISPACE ICEPS2 / iEPS (compact EPS) | 1 | 184 | extrait, pas encore vérifié dans le document | 10 % | 202 |
| obc | AcubeSAT (SpaceDot) OBC/ADCS board | 1 | 80 | supposé | 20 % | 96 |
| mtq | ISISPACE iMTQ v2 | 1 | 200 | supposé | 20 % | 240 |
| radio | Libre Space Foundation SatNOGS COMMS | 1 | 90 | supposé | 20 % | 108 |
| sun | SolarMEMS nanoSSOC-D60 | 2 | 6 | extrait, pas encore vérifié dans le document | 10 % | 14 |
| antenna | ISISPACE AntS deployable antenna system | 1 | 89 | extrait, pas encore vérifié dans le document | 10 % | 98 |
| tray | GenCube Unit tray | 1 | 120 | supposé | 20 % | 144 |
| end-adapter | GenCube End adapter plate | 1 | 46 | calculé | 10 % | 50 |
| end-adapter-fixed | GenCube End adapter plate | 1 | 46 | calculé | 10 % | 50 |
| mid-tie | GenCube Mid-stack tie frame | 1 | 24 | calculé | 10 % | 26 |
| payload | Camera | 1 | 900 | supposé | 20 % | 1 080 |
| structure | Structure 3U avec tiges et entretoises | 1 | 420 | supposé | 20 % | 504 |
| panels | Panneaux solaires de corps | 4 | 150 | extrait, pas encore vérifié dans le document | 10 % | 660 |
| harness | Harnais et visserie | 1 | 150 | supposé | 20 % | 180 |
| adapters | Adaptateurs dans l'empilement | 2 | 25 | supposé | 20 % | 60 |
| Total |  |  | 3 011 |  |  | 3 513 |

## Marge par rapport à la limite de masse au lancement

| Grandeur | Valeur | Base |
|---|---|---|
| Masse de base | 3,011 kg | somme des éléments |
| Masse avec provision | 3,513 kg | politique de marges |
| Limite de masse pour cette taille | 6,00 kg | CubeSat Design Specification Rev 14.1, February 2022 ; extrait, pas encore vérifié dans le document |
| Marge système par rapport à la limite | 41,4 % | politique : au moins 20 % |
| Résultat | conforme |  |

Aucun fournisseur de lancement n'est choisi : la limite est donc le maximum type de la CubeSat Design Specification. Les fournisseurs diffèrent : vérifier la limite du déployeur une fois celui-ci choisi.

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
