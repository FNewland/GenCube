# Bilan de liaison

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Chaque liaison radio à 10 degrés d'élévation, pour une marge exigée de 3,0 dB.

## Liaison ttc (UHF, downlink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Réseau de quatre antennes Yagi croisées, 435 à 438 MHz | supposé |
| Fréquence | 437,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | -1,0 dBW |  |
| Distance oblique | 1 570 km | altitude de 450 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 149,2 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 5,6 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | -11,0 dB/K |  |
| C/N0 | 61,8 dBHz |  |
| Débit | 9 600 bit/s ; 39,8 dBHz |  |
| Eb/N0 requis | 13,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 6,5 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 4,1 | 6,5 | 8,4 | 9,9 | 12,5 | 15,0 | 16,7 | 17,8 |

## Liaison ttc (UHF, uplink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Réseau de quatre antennes Yagi croisées, 435 à 438 MHz | supposé |
| Fréquence | 437,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | 35,0 dBW |  |
| Distance oblique | 1 570 km | altitude de 450 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 149,2 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 5,6 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | -28,8 dB/K |  |
| C/N0 | 80,1 dBHz |  |
| Débit | 9 600 bit/s ; 39,8 dBHz |  |
| Eb/N0 requis | 13,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 24,7 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 22,3 | 24,7 | 26,6 | 28,2 | 30,7 | 33,3 | 34,9 | 36,1 |

## Liaison data-down (S, downlink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Parabole de 2,4 m, 2200 à 2290 MHz | supposé |
| Fréquence | 2 245,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | 8,5 dBW |  |
| Distance oblique | 1 570 km | altitude de 450 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 163,4 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 2,8 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | 10,2 dB/K |  |
| C/N0 | 81,1 dBHz |  |
| Débit | 1 000 000 bit/s ; 60,0 dBHz |  |
| Eb/N0 requis | 4,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 14,6 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 11,6 | 14,6 | 16,7 | 18,4 | 21,0 | 23,6 | 25,3 | 26,4 |

Les fréquences sont provisoires. L'autorité de régulation les assigne, et l'usage des bandes amateur est coordonné par l'IARU.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
