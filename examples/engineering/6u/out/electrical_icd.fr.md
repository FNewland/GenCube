# Document de contrôle des interfaces électriques

Mission : Engineering example 6U (eng-example-6u), référence version 0.1, 6U, profil GC-B.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Interfaces électriques de la conception sur le profil d'épine dorsale GC-B : broches de l'épine dorsale, rails et ports de chaque équipement.

## Épine dorsale

| Broche | Fonction | Remarque |
|---|---|---|
| H1-1 | CAN_A_L |  |
| H1-3 | CAN_A_H |  |
| H1-21 | I2C_B_SCL | redundant I2C bus |
| H1-23 | I2C_B_SDA | redundant I2C bus |
| H1-41 | I2C_A_SDA |  |
| H1-43 | I2C_A_SCL |  |
| H2-25 | P5V |  |
| H2-26 | P5V |  |
| H2-27 | P3V3 |  |
| H2-28 | P3V3 |  |
| H2-29 | GND |  |
| H2-30 | GND |  |
| H2-31 | GND |  |
| H2-32 | GND |  |
| H2-45 | VBAT |  |
| H2-46 | VBAT |  |

Toute broche absente de cette liste est ouverte par défaut et ne passe jamais d'une carte à l'autre.

| Rail | Minimum (V) | Maximum (V) | Confiance | Remarque |
|---|---|---|---|---|
| VBAT | inconnu | inconnu | inconnu | depends on battery_voltage_class, which is undecided |
| P5V | 4,750 | 5,250 | supposé | 5 V nominal, assumed tolerance of 5 % either way at the stack pins, load regulation and connector drop included |
| P3V3 | 3,135 | 3,465 | supposé | 3.3 V nominal, assumed tolerance of 5 % either way at the stack pins, load regulation and connector drop included |

Courant de travail par broche : 2,0 A (supposé).

### Signaux transmis entre les empilements

- CORE: Tous les signaux du noyau des broches ci-dessus.
- CAN_B: Second bus CAN (CAN_B_L, CAN_B_H). Sa place dans un empilement n'est pas décidée.
- SHUTDOWN: Ligne d'arrêt.
- DEBUG_PORT: Port de mise au point externe.

## Équipements et leurs ports

| Repère | Élément | Emplacement | Classes de port | Données d'interface |
|---|---|---|---|---|
| eps | GomSpace NanoPower P60 Dock | empilement bus, position 1 | P7 | incomplet : 7 élément(s) à téléverser |
| batt | GomSpace NanoPower BP4 | empilement bus, position 2 | P7 | incomplet : 7 élément(s) à téléverser |
| obc | EnduroSat OBC Type II (2018) | empilement bus, position 3 | P7 | incomplet : 7 élément(s) à téléverser |
| radio | ISISPACE TRXVU | empilement bus, position 4 | P7 | incomplet : 7 élément(s) à téléverser |
| adcs | GomSpace NanoDock ADCS-6 | empilement avionics, position 1 | P7 | incomplet : 7 élément(s) à téléverser |
| stx | ISISPACE TXS / TXS2 S-band transmitter | empilement avionics, position 2 | P7 | incomplet : 7 élément(s) à téléverser |
| payload | Imager | payload | P3, P8 | élément sur mesure : défini par la mission |

## Données de fabricant à téléverser

La conception repose sur des données absentes du catalogue public. Tant que ces éléments ne sont pas dans le dépôt privé, la description des interfaces est incomplète.

- eps : brochage du connecteur d'empilement (pins)
- eps : plages de tension et limites de courant (electrical_limits)
- eps : schéma de masse et liaison des trous de fixation (grounding)
- eps : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- batt : brochage du connecteur d'empilement (pins)
- batt : plages de tension et limites de courant (electrical_limits)
- batt : schéma de masse et liaison des trous de fixation (grounding)
- batt : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- obc : brochage du connecteur d'empilement (pins)
- obc : plages de tension et limites de courant (electrical_limits)
- obc : schéma de masse et liaison des trous de fixation (grounding)
- obc : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- radio : brochage du connecteur d'empilement (pins)
- radio : plages de tension et limites de courant (electrical_limits)
- radio : schéma de masse et liaison des trous de fixation (grounding)
- radio : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- adcs : brochage du connecteur d'empilement (pins)
- adcs : plages de tension et limites de courant (electrical_limits)
- adcs : schéma de masse et liaison des trous de fixation (grounding)
- adcs : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- stx : brochage du connecteur d'empilement (pins)
- stx : plages de tension et limites de courant (electrical_limits)
- stx : schéma de masse et liaison des trous de fixation (grounding)
- stx : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)

## Règles de la plateforme

- Les lignes d'inhibition passent uniquement par harnais. Une carte d'adaptation ne porte aucune fonction d'inhibition.
- Chaque carte du catalogue rejoint l'épine dorsale par sa propre variante d'adaptateur.
- Une broche hors du noyau de l'épine dorsale n'est reliée que là où une variante d'adaptateur le prévoit.
- Chaque bus CAN a deux terminaisons et chaque bus I2C un seul jeu de résistances de tirage.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
