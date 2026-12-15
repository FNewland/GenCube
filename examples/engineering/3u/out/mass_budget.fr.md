# Bilan de masse

Mission : Engineering example 3U (eng-example-3u), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Masse de chaque élément avec le niveau de confiance de sa valeur. Un élément dont personne n'a fourni la masse est indiqué comme inconnu et laisse le total incomplet.

| Repère | Élément | Qté | Masse unitaire (g) | Confiance | Provision | Masse avec provision (g) |
|---|---|---|---|---|---|---|
| eps | ISISPACE ICEPS2 / iEPS (compact EPS) | 1 | 184 | extrait, pas encore vérifié dans le document | 10 % | 202 |
| obc | AcubeSAT (SpaceDot) OBC/ADCS board | 1 | 80 | supposé | 20 % | 96 |
| radio | Libre Space Foundation SatNOGS COMMS | 1 | 90 | supposé | 20 % | 108 |
| mtq | ISISPACE iMTQ v2 | 1 | 200 | supposé | 20 % | 240 |
| stx | ISISPACE TXS / TXS2 S-band transmitter | 1 | 132 | extrait, pas encore vérifié dans le document | 10 % | 145 |
| tray | GenCube Unit tray | 1 | 120 | supposé | 20 % | 144 |
| payload | Camera | 1 | 1 500 | supposé | 20 % | 1 800 |
| structure | Structure 3U avec tiges et entretoises | 1 | 420 | supposé | 20 % | 504 |
| panels | Panneaux solaires de corps | 4 | 150 | extrait, pas encore vérifié dans le document | 10 % | 660 |
| wings | Ailes 3U déployables | 2 | 220 | supposé | 20 % | 528 |
| antenna | Antenne UHF déployable | 1 | 90 | supposé | 20 % | 108 |
| patch | Antenne patch en bande S | 1 | 60 | extrait, pas encore vérifié dans le document | 10 % | 66 |
| harness | Harnais et visserie | 1 | 150 | supposé | 20 % | 180 |
| Total |  |  | 4 066 |  |  | 4 782 |

## Marge par rapport à la limite de masse au lancement

| Grandeur | Valeur | Base |
|---|---|---|
| Masse de base | 4,066 kg | somme des éléments |
| Masse avec provision | 4,782 kg | politique de marges |
| Limite de masse pour cette taille | 6,00 kg | CubeSat Design Specification Rev 14.1, February 2022 ; extrait, pas encore vérifié dans le document |
| Marge système par rapport à la limite | 20,3 % | politique : au moins 20 % |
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
