# Bilan de liaison

Mission : Engineering example 1U (eng-example-1u), référence version 0.1, 1U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Chaque liaison radio à 10 degrés d'élévation, pour une marge exigée de 3,0 dB.

## Liaison ttc-down (UHF, downlink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Réseau de quatre antennes Yagi croisées, 435 à 438 MHz | supposé |
| Fréquence | 437,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | -1,0 dBW |  |
| Distance oblique | 1 633 km | altitude de 475 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 149,5 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 5,6 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | -11,0 dB/K |  |
| C/N0 | 61,5 dBHz |  |
| Débit | 9 600 bit/s ; 39,8 dBHz |  |
| Eb/N0 requis | 13,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 6,2 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 3,8 | 6,2 | 8,0 | 9,5 | 12,0 | 14,6 | 16,2 | 17,4 |

## Liaison ttc-up (UHF, uplink)

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de station sol | Réseau de quatre antennes Yagi croisées, 435 à 438 MHz | supposé |
| Fréquence | 437,0 MHz | valeur provisoire jusqu'à l'assignation |
| PIRE | 35,0 dBW |  |
| Distance oblique | 1 633 km | altitude de 475 km, élévation de 10 degrés |
| Affaiblissement en espace libre | 149,5 dB |  |
| Pertes de trajet (atmosphère, ionosphère, polarisation, pointage) | 5,6 dB | data/envelope/inputs/link.yaml, supposé |
| Facteur de mérite G/T du récepteur | -28,8 dB/K |  |
| C/N0 | 79,7 dBHz |  |
| Débit | 9 600 bit/s ; 39,8 dBHz |  |
| Eb/N0 requis | 13,5 dB | supposé |
| Perte d'implémentation | 2,0 dB | supposé |
| Marge | 24,4 dB | politique : au moins 3,0 dB |
| Résultat | conforme |  |

Les valeurs radio sont celles de la radio de référence de l'enveloppe ; le fichier d'ingénierie n'en donne aucune.

| Élévation (deg) | 5 | 10 | 15 | 20 | 30 | 45 | 60 | 90 |
|---|---|---|---|---|---|---|---|---|
| Marge (dB) | 22,0 | 24,4 | 26,2 | 27,8 | 30,3 | 32,8 | 34,4 | 35,6 |

Les fréquences sont provisoires. L'autorité de régulation les assigne, et l'usage des bandes amateur est coordonné par l'IARU.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
