# Document de contrôle des interfaces électriques

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Interfaces électriques de la conception sur le profil d'épine dorsale GC-A : broches de l'épine dorsale, rails et ports de chaque équipement.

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
| VBAT | 6,000 | 8,400 | confirmé | two cells in series (owner ruling) |
| P5V | 4,750 | 5,250 | supposé | 5 V nominal, assumed tolerance of 5 % either way at the stack pins, load regulation and connector drop included |
| P3V3 | 3,135 | 3,465 | supposé | 3.3 V nominal, assumed tolerance of 5 % either way at the stack pins, load regulation and connector drop included |

Courant de travail par broche : 2,0 A (supposé).

## Équipements et leurs ports

| Repère | Élément | Emplacement | Classes de port | Données d'interface |
|---|---|---|---|---|
| eps | ISISPACE ICEPS2 / iEPS (compact EPS) | empilement main, position 1 | P7 | incomplet : 7 élément(s) à téléverser |
| obc | AcubeSAT (SpaceDot) OBC/ADCS board | empilement main, position 2 | P7 | incomplet : 6 élément(s) à téléverser |
| mtq | ISISPACE iMTQ v2 | empilement main, position 3 | P7 | incomplet : 7 élément(s) à téléverser |
| radio | Libre Space Foundation SatNOGS COMMS | empilement main, position 4 | P7 | incomplet : 6 élément(s) à téléverser |
| sun | SolarMEMS nanoSSOC-D60 | side panels | inconnu | incomplet : 7 élément(s) à téléverser |
| antenna | ISISPACE AntS deployable antenna system | +Z end | inconnu | incomplet : 7 élément(s) à téléverser |
| tray | GenCube Unit tray | payload bay | inconnu | incomplet : 2 élément(s) à téléverser |
| end-adapter | GenCube End adapter plate | stack end, nut side | inconnu | incomplet : 4 élément(s) à téléverser |
| end-adapter-fixed | GenCube End adapter plate | stack end, fixed side | inconnu | incomplet : 4 élément(s) à téléverser |
| mid-tie | GenCube Mid-stack tie frame | mid stack | inconnu | incomplet : 4 élément(s) à téléverser |
| payload | Camera | payload | P3, P8 | élément sur mesure : défini par la mission |

## Données de fabricant à téléverser

La conception repose sur des données absentes du catalogue public. Tant que ces éléments ne sont pas dans le dépôt privé, la description des interfaces est incomplète.

- eps : brochage du connecteur d'empilement (pins)
- eps : plages de tension et limites de courant (electrical_limits)
- eps : schéma de masse et liaison des trous de fixation (grounding)
- eps : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- obc : plages de tension et limites de courant (electrical_limits)
- obc : schéma de masse et liaison des trous de fixation (grounding)
- obc : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- mtq : brochage du connecteur d'empilement (pins)
- mtq : plages de tension et limites de courant (electrical_limits)
- mtq : schéma de masse et liaison des trous de fixation (grounding)
- mtq : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- radio : plages de tension et limites de courant (electrical_limits)
- radio : schéma de masse et liaison des trous de fixation (grounding)
- radio : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- sun : brochages des autres connecteurs (pins)
- sun : plages de tension et limites de courant (electrical_limits)
- sun : schéma de masse et liaison des trous de fixation (grounding)
- sun : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- antenna : brochages des autres connecteurs (pins)
- antenna : plages de tension et limites de courant (electrical_limits)
- antenna : schéma de masse et liaison des trous de fixation (grounding)
- antenna : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)
- tray : schéma de masse et liaison des trous de fixation (grounding)
- end-adapter : bonding_resistance (grounding)
- end-adapter-fixed : bonding_resistance (grounding)
- mid-tie : bonding_resistance (grounding)

## Règles de la plateforme

- Les lignes d'inhibition passent uniquement par harnais. Une carte d'adaptation ne porte aucune fonction d'inhibition.
- Chaque carte du catalogue rejoint l'épine dorsale par sa propre variante d'adaptateur.
- Une broche hors du noyau de l'épine dorsale n'est reliée que là où une variante d'adaptateur le prévoit.
- Chaque bus CAN a deux terminaisons et chaque bus I2C un seul jeu de résistances de tirage.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.
