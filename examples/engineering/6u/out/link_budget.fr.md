# Bilan de liaison

Mission : Engineering example 6U (eng-example-6u), référence version 0.1, 6U, profil GC-B.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Chaque liaison radio à 10 degrés d'élévation, pour une marge exigée de 3,0 dB.

## Liaison ttc (UHF, downlink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Réseau de quatre antennes Yagi croisées, 435 à 438 MHz | supposé |
| Fréquence | 437,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | -1,0 dBW |  |
| Distance oblique | 1 816 km | altitude de 550 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 150,4 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 5,6 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | -11,0 dB/K |  |
| C/N0 | 60,6 dBHz |  |
| Débit | 9 600 bit/s ; 39,8 dBHz |  |
| Eb/N0 requis | 13,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 5,2 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 3,0 | 5,2 | 7,0 | 8,5 | 10,9 | 13,4 | 14,9 | 16,1 |

## Liaison ttc (UHF, uplink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Réseau de quatre antennes Yagi croisées, 435 à 438 MHz | supposé |
| Fréquence | 437,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | 35,0 dBW |  |
| Distance oblique | 1 816 km | altitude de 550 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 150,4 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 5,6 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | -28,8 dB/K |  |
| C/N0 | 78,8 dBHz |  |
| Débit | 9 600 bit/s ; 39,8 dBHz |  |
| Eb/N0 requis | 13,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 23,5 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 21,2 | 23,5 | 25,2 | 26,7 | 29,1 | 31,6 | 33,2 | 34,3 |

## Liaison data-down (S, downlink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Parabole de 3,7 m, 2200 à 2290 MHz | supposé |
| Fréquence | 2 245,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | 8,5 dBW |  |
| Distance oblique | 1 816 km | altitude de 550 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 164,7 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 2,8 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | 13,9 dB/K |  |
| C/N0 | 83,6 dBHz |  |
| Débit | 1 000 000 bit/s ; 60,0 dBHz |  |
| Eb/N0 requis | 4,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 17,1 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 14,3 | 17,1 | 19,1 | 20,6 | 23,1 | 25,7 | 27,3 | 28,5 |

## Liaison data-x (X, downlink)

Aucun cas de référence pour cette liaison (X, downlink) dans l'enveloppe. Une analyse de liaison est nécessaire.

Les fréquences sont provisoires. L'autorité de régulation les assigne, et l'usage des bandes amateur est coordonné par l'IARU.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
