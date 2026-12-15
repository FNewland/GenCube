# Bilan de masse

Mission : Engineering example 1U (eng-example-1u), référence version 0.1, 1U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Masse de chaque élément avec le niveau de confiance de sa valeur. Un élément dont personne n'a fourni la masse est indiqué comme inconnu et laisse le total incomplet.

| Repère | Élément | Qté | Masse unitaire (g) | Confiance | Provision | Masse avec provision (g) |
|---|---|---|---|---|---|---|
| eps | GomSpace NanoPower P31u | 1 | 100 | de seconde main | 10 % | 110 |
| obc | SpaceLab UFSC OBDH 2.0 | 1 | 60 | supposé | 20 % | 72 |
| radio | Libre Space Foundation SatNOGS COMMS | 1 | 90 | supposé | 20 % | 108 |
| payload | Sensor payload | 1 | 150 | supposé | 20 % | 180 |
| structure | Structure 1U avec tiges et entretoises | 1 | 180 | supposé | 20 % | 216 |
| panels | Panneaux solaires de corps | 4 | 50 | extrait, pas encore vérifié dans le document | 10 % | 220 |
| antenna | Antenne UHF déployable | 1 | 90 | supposé | 20 % | 108 |
| harness | Harnais et visserie | 1 | 50 | supposé | 20 % | 60 |
| Total |  |  | 920 |  |  | 1 074 |

## Marge par rapport à la limite de masse au lancement

| Grandeur | Valeur | Base |
|---|---|---|
| Masse de base | 0,920 kg | somme des éléments |
| Masse avec provision | 1,074 kg | politique de marges |
| Limite de masse pour cette taille | 2,50 kg | EXOpod Nova User Manual Rev 1.2, June 2024 ; extrait, pas encore vérifié dans le document |
| Marge système par rapport à la limite | 57,0 % | politique : au moins 20 % |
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
