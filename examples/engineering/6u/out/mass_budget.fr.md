# Bilan de masse

Mission : Engineering example 6U (eng-example-6u), référence version 0.1, 6U, profil GC-B.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Masse de chaque élément avec le niveau de confiance de sa valeur. Un élément dont personne n'a fourni la masse est indiqué comme inconnu et laisse le total incomplet.

| Repère | Élément | Qté | Masse unitaire (g) | Confiance | Provision | Masse avec provision (g) |
|---|---|---|---|---|---|---|
| eps | GomSpace NanoPower P60 Dock | 1 | 80 | extrait, pas encore vérifié dans le document | 10 % | 88 |
| batt | GomSpace NanoPower BP4 | 2 | 270 | supposé | 20 % | 648 |
| obc | EnduroSat OBC Type II (2018) | 1 | 58 | de seconde main | 10 % | 64 |
| radio | ISISPACE TRXVU | 1 | 75 | extrait, pas encore vérifié dans le document | 10 % | 82 |
| adcs | GomSpace NanoDock ADCS-6 | 1 | 64 | extrait, pas encore vérifié dans le document | 10 % | 70 |
| stx | ISISPACE TXS / TXS2 S-band transmitter | 1 | 132 | extrait, pas encore vérifié dans le document | 10 % | 145 |
| payload | Imager | 1 | 3 000 | supposé | 20 % | 3 600 |
| structure | Structure 6U avec deux cages d'empilement | 1 | 1 100 | supposé | 20 % | 1 320 |
| panels | Panneaux solaires de corps | 1 | 900 | supposé | 20 % | 1 080 |
| wings | Ailes 6U déployables | 2 | 420 | supposé | 20 % | 1 008 |
| wheels | Roues de réaction et capteurs | 1 | 600 | supposé | 20 % | 720 |
| antennas | Antenne UHF et patch en bande S | 1 | 150 | supposé | 20 % | 180 |
| harness | Harnais, liaison d'épine dorsale et visserie | 1 | 350 | supposé | 20 % | 420 |
| Total |  |  | 7 889 |  |  | 9 426 |

## Marge par rapport à la limite de masse au lancement

| Grandeur | Valeur | Base |
|---|---|---|
| Masse de base | 7,889 kg | somme des éléments |
| Masse avec provision | 9,426 kg | politique de marges |
| Limite de masse pour cette taille | 12,00 kg | CubeSat Design Specification Rev 14.1, February 2022 ; extrait, pas encore vérifié dans le document |
| Marge système par rapport à la limite | 21,5 % | politique : au moins 20 % |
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
