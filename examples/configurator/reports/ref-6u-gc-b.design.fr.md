# Rapport de conception : GenCube reference 6U

Mission `ref-6u-gc-b`, taille 6U, profil GC-B, référence 0.1 du 2026-12-15.

**État.** La conception est INCOMPLÈTE : 107 élément(s) à définir ou à téléverser pour 11 pièce(s).

Constats : 0 erreur(s), 21 avertissement(s), 7 remarque(s).

Ce rapport n'emploie que des données du niveau public.

## Paramètres et hypothèses

- Pas entre cartes de 15,00 mm (tiré du profil).
- Sur la longueur de rail, 20,0 mm au total sont comptés comme non utilisables à l'intérieur de la structure (butées de rail, cadres d'extrémité et panneaux aux deux bouts). Valeur supposée tant que la structure n'est pas choisie.
- Un adaptateur dans l'empilement ajoute 13,6 mm sous sa carte. La valeur est lue dans le bilan de hauteur de la carte vierge d'adaptateur (gencube hw height), où deux hauteurs de corps de connecteur sont des estimations.
- Chaque adaptateur réalisé est compté pour 25,0 g. Valeur supposée tant que les cartes vierges d'adaptateur ne sont pas conçues.
- Le harnais et la visserie sont comptés pour 5,0 % de la masse listée. Valeur supposée.
- Estimation du centre de gravité : chaque carte d'empilement est une masse ponctuelle au milieu de son emplacement, sur l'axe de la colonne de son empilement ; la position 1 se trouve à l'extrémité -Z de la longueur utilisable ; la charge utile se trouve à l'extrémité +Z ; un équipement hors des empilements sans position connue est placé au centre géométrique. C'est une première estimation, à remplacer par les propriétés de masse issues de la CAO.

## Pièces

| Désignateur | Pièce | Catégorie | Empilement / position | Options | Niveau de données |
|---|---|---|---|---|---|
| battery | GomSpace NanoPower BPX | battery | power / 1 | - | public |
| eps | GomSpace NanoPower P60 Dock | eps | power / 2 | - | public |
| obc | SpaceLab UFSC OBDH 2.0 | obc | avionics / 1 | - | public |
| adcs | AcubeSAT (SpaceDot) OBC/ADCS board | obc | avionics / 2 | - | public |
| mtq | ISISPACE iMTQ v2 | magnetorquer | avionics / 3 | - | public |
| radio | Libre Space Foundation SatNOGS COMMS | uhf_radio | avionics / 4 | - | public |
| xtx | EnduroSat X-band Transmitter (2019) | xband_tx | payload / 1 | - | public |
| wheels | CubeSpace CubeWheel Gen 2 CW0017 | reaction_wheel | wheel bracket | - | public |
| sun | SolarMEMS nanoSSOC-D60 | sun_sensor | side panels | - | public |
| antenna | ISISPACE AntS deployable antenna system | antenna | +Z end | - | public |
| tray | GenCube Unit tray | mechanical_adapter | payload bay | - | public |

## Ordre d'empilement et plan des emplacements

### Empilement avionics

Ordre donné par la mission : obc, adcs, mtq, radio. Ordre selon la règle : adcs, obc, mtq, radio.

| Position | Désignateur | Pas | Hauteur d'après | Adaptateur | Hauteur (mm) | Depuis l'extrémité de référence (mm) |
|---|---|---|---|---|---|---|
| 1 | obc | 1 | un pas, supposé | carte vierge d'ordinateur | 28,60 | 5,00 |
| 2 | adcs | 1 | un pas, supposé | carte vierge d'ordinateur | 28,60 | 33,60 |
| 3 | mtq | 1 | un pas, supposé | pas d'adaptateur | 15,00 | 62,20 |
| 4 | radio | 1 | un pas, supposé | carte vierge de charge | 28,60 | 77,20 |

Longueur de l'empilement : 100,40 mm entre les faces intérieures des adaptateurs d'extrémité, dans la colonne 0. La vérification mécanique (gencube mech check-stack) donne la même longueur.

### Empilement payload

Ordre donné par la mission : xtx. Ordre selon la règle : xtx.

| Position | Désignateur | Pas | Hauteur d'après | Adaptateur | Hauteur (mm) | Depuis l'extrémité de référence (mm) |
|---|---|---|---|---|---|---|
| 1 | xtx | 1 | un pas, supposé | pas d'adaptateur | 15,00 | 5,00 |

Longueur de l'empilement : 14,60 mm entre les faces intérieures des adaptateurs d'extrémité, dans la colonne 1. La vérification mécanique (gencube mech check-stack) donne la même longueur.

### Empilement power

Ordre donné par la mission : battery, eps. Ordre selon la règle : battery, eps.

| Position | Désignateur | Pas | Hauteur d'après | Adaptateur | Hauteur (mm) | Depuis l'extrémité de référence (mm) |
|---|---|---|---|---|---|---|
| 1 | battery | 1 | un pas, supposé | pas d'adaptateur | 15,00 | 105,40 |
| 2 | eps | 1 | un pas, supposé | pas d'adaptateur | 15,00 | 120,40 |

Longueur de l'empilement : 29,60 mm entre les faces intérieures des adaptateurs d'extrémité, dans la colonne 0. La vérification mécanique (gencube mech check-stack) donne la même longueur.

Longueur de rail 366,0 mm, longueur utilisable à l'intérieur 346,0 mm, longueur de la charge utile 150,0 mm.

| Colonne | Empilements (mm) | Charge utile (mm) | Marge (mm) | Convient |
|---|---|---|---|---|
| 0 | 130,00 | 0,0 | 216,00 | oui |
| 1 | 14,60 | 150,0 | 181,40 | oui |

## Contrôle d'empilement des cartes nues

### Empilement power

Broches employées : -.

- [avertissement] eps : aucun brochage d'empilement n'est chargé ; ses broches n'ont pas été contrôlées.

### Empilement avionics

Broches employées : accord: 10, utilisée par une seule carte: 43, conflit: 12.

- [erreur] H1-7 : signaux différents. obc a GPIO (GPIO_0), radio a UART_RX (UART_C_FROM_BUS).
- [erreur] H1-8 : signaux différents. obc a GPIO (GPIO_1), radio a UART_RX (UART_D_FROM_BUS).
- [erreur] H1-9 : signaux différents. obc a GPIO (GPIO_2), radio a SPI_CS (SPI_A_CS).
- [erreur] H1-11 : signaux différents. obc a GPIO (GPIO_3), radio a SPI_SCK (SPI_A_CLK).
- [erreur] H1-12 : signaux différents. obc a GPIO (GPIO_7), radio a SPI_MISO (SPI_A_MISO).
- [erreur] H1-45 : alimentation contre masse. obc a P3V3 (VCC_3V3), adcs a GND (GND).
- [erreur] H1-46 : alimentation contre masse. obc a P3V3 (VCC_3V3), adcs a GND (GND).
- [erreur] H2-3 : signaux différents. obc a GPIO (GPIO_4), adcs a CAN_B_H (CAN2+).
- [erreur] H2-11 : alimentation contre signal. obc a SPI_MOSI (SPI_0_MOSI), radio a VBAT (VBAT_2).
- [erreur] H2-12 : alimentation contre signal. obc a SPI_SCK (SPI_0_CLK), radio a VBAT (VBAT_1).
- [erreur] H2-49 : alimentation contre signal. obc a I2C_A_SDA (I2C_1_SDA), adcs a P_OTHER (EPS_12V_SU).
- [erreur] H2-51 : alimentation contre signal. obc a I2C_A_SCL (I2C_1_SCL), adcs a P_OTHER (EPS_5V_ADM).
- [avertissement] mtq : aucun brochage d'empilement n'est chargé ; ses broches n'ont pas été contrôlées.
- [note] obc a besoin d'un adaptateur (carte vierge d'ordinateur) : 30 broche(s) à laisser ouverte(s), dont 12 dangereuse(s).
- [note] adcs a besoin d'un adaptateur (carte vierge d'ordinateur) : 17 broche(s) à laisser ouverte(s), dont 5 dangereuse(s).
- [note] radio a besoin d'un adaptateur (carte vierge de charge) : 18 broche(s) à laisser ouverte(s), dont 7 dangereuse(s).

### Empilement payload

Broches employées : -.

- [avertissement] xtx : aucun brochage d'empilement n'est chargé ; ses broches n'ont pas été contrôlées.

Le contrôle ci-dessus porte sur les cartes telles que livrées, empilées sans adaptateur. Les réalisations d'adaptateur ci-dessous laissent ouverte chaque broche en conflit.

## Réalisations d'adaptateur

| Désignateur | Carte vierge | État | Broches reliées | Broches ouvertes | Broches à risque | Liaisons | À confirmer |
|---|---|---|---|---|---|---|---|
| battery | pas d'adaptateur | sans connecteur d'empilement | - | - | - | - | - |
| eps | pas d'adaptateur | brochage nécessaire | - | - | - | - | - |
| obc | carte vierge d'ordinateur | réalisation proposée | 10 | 30 | H1-7, H1-8, H1-9, H1-11, H1-12, H1-45, H1-46, H2-3, H2-11, H2-12, H2-49, H2-51 | H1-45->H2-27 (L1), H1-46->H2-28 (L2) | - |
| adcs | carte vierge d'ordinateur | réalisation proposée | 8 | 17 | H1-45, H1-46, H2-3, H2-49, H2-51 | - | - |
| mtq | pas d'adaptateur | brochage nécessaire | - | - | - | - | - |
| radio | carte vierge de charge | réalisation proposée | 12 | 18 | H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12 | - | - |
| xtx | pas d'adaptateur | brochage nécessaire | - | - | - | - | - |

### Adaptateur de obc (`spacelab.obdh2.gc-b`)

Reliées (fonction et broche de l'épine dorsale, puis broche de la carte si elle diffère) : I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46, P3V3 H2-27->H1-45, P3V3 H2-28->H1-46
Laissées ouvertes : H1-7, H1-8, H1-9, H1-11, H1-12, H1-17, H1-18, H1-19, H1-20, H1-29, H1-30, H1-31, H1-32, H1-35, H1-37, H1-39, H1-40, H1-45, H1-46, H2-3, H2-4, H2-8, H2-11, H2-12, H2-13, H2-14, H2-35, H2-36, H2-49, H2-51
Broches ouvertes qui pourraient être sorties, par classe de port : P1: H2-49, H2-51; P4: H1-17, H1-19; P8: H1-35, H1-37, H1-39, H1-40, H2-11, H2-12, H2-13, H2-14

Contrôles avant la première mise sous tension :

1. Vérifier le brochage de la carte par rapport au document du fabricant avant de fabriquer l'adaptateur.
2. Essai de continuité : chaque broche bloquée ouverte, chaque broche reliée connectée, aucun court-circuit entre voisines.
3. Avant de monter la carte du catalogue : alimenter l'empilement avec l'adaptateur seul et mesurer le 5 V, le 3,3 V et le bus batterie sur les broches de l'adaptateur côté carte. Toute broche non reliée doit être ouverte.
4. Mesurer que chaque broche à risque est ouverte entre le côté carte et le côté épine dorsale : H1-7, H1-8, H1-9, H1-11, H1-12, H1-45, H1-46, H2-3, H2-11, H2-12, H2-49, H2-51.
5. Vérifier la continuité de chaque liaison et l'isolement du côté non relié : H1-45->H2-27, H1-46->H2-28.
6. Hors tension, mesurer la résistance entre SDA et le 3,3 V, puis entre SCL et le 3,3 V, sur l'empilement assemblé ; elle doit correspondre à un seul jeu de résistances de tirage.
7. Mesurer la résistance et la capacité entre les trous de fixation de la carte et le 0 V avant de la monter sur des entretoises conductrices.

### Adaptateur de adcs (`acubesat.obc-adcs.v2-5.gc-b`)

Reliées (fonction et broche de l'épine dorsale, puis broche de la carte si elle diffère) : CAN_A_L H1-1, CAN_A_H H1-3, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32
Laissées ouvertes : H1-45, H1-46, H1-47, H1-48, H1-49, H1-50, H1-52, H2-1, H2-3, H2-17, H2-18, H2-19, H2-20, H2-47, H2-48, H2-49, H2-51
Broches ouvertes qui pourraient être sorties, par classe de port : P3: H2-1, H2-3; P4: H2-17, H2-18, H2-19, H2-20

Contrôles avant la première mise sous tension :

1. Vérifier le brochage de la carte par rapport au document du fabricant avant de fabriquer l'adaptateur.
2. Essai de continuité : chaque broche bloquée ouverte, chaque broche reliée connectée, aucun court-circuit entre voisines.
3. Avant de monter la carte du catalogue : alimenter l'empilement avec l'adaptateur seul et mesurer le 5 V, le 3,3 V et le bus batterie sur les broches de l'adaptateur côté carte. Toute broche non reliée doit être ouverte.
4. Mesurer que chaque broche à risque est ouverte entre le côté carte et le côté épine dorsale : H1-45, H1-46, H2-3, H2-49, H2-51.
5. Hors tension, mesurer la résistance entre SDA et le 3,3 V, puis entre SCL et le 3,3 V, sur l'empilement assemblé ; elle doit correspondre à un seul jeu de résistances de tirage.
6. Hors tension, mesurer environ 60 ohms entre CAN haut et CAN bas sur l'empilement assemblé (deux terminaisons de 120 ohms).
7. Mesurer la résistance et la capacité entre les trous de fixation de la carte et le 0 V avant de la monter sur des entretoises conductrices.

### Adaptateur de radio (`libre-space.satnogs-comms.v0-3.gc-b`)

Reliées (fonction et broche de l'épine dorsale, puis broche de la carte si elle diffère) : CAN_A_L H1-1, CAN_A_H H1-3, I2C_B_SCL H1-21, I2C_B_SDA H1-23, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46
Laissées ouvertes : H1-2, H1-4, H1-5, H1-6, H1-7, H1-8, H1-9, H1-10, H1-11, H1-12, H1-13, H1-15, H1-22, H1-24, H1-33, H1-34, H2-11, H2-12
Broches ouvertes qui pourraient être sorties, par classe de port : P3: H1-2, H1-4; P4: H1-5, H1-6, H1-7, H1-8, H1-13, H1-15, H1-22, H1-24; P8: H1-9, H1-10, H1-11, H1-12

Contrôles avant la première mise sous tension :

1. Vérifier le brochage de la carte par rapport au document du fabricant avant de fabriquer l'adaptateur.
2. Essai de continuité : chaque broche bloquée ouverte, chaque broche reliée connectée, aucun court-circuit entre voisines.
3. Avant de monter la carte du catalogue : alimenter l'empilement avec l'adaptateur seul et mesurer le 5 V, le 3,3 V et le bus batterie sur les broches de l'adaptateur côté carte. Toute broche non reliée doit être ouverte.
4. Mesurer que chaque broche à risque est ouverte entre le côté carte et le côté épine dorsale : H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12.
5. Hors tension, mesurer la résistance entre SDA et le 3,3 V, puis entre SCL et le 3,3 V, sur l'empilement assemblé ; elle doit correspondre à un seul jeu de résistances de tirage.
6. Hors tension, mesurer environ 60 ohms entre CAN haut et CAN bas sur l'empilement assemblé (deux terminaisons de 120 ohms).
7. Mesurer la résistance et la capacité entre les trous de fixation de la carte et le 0 V avant de la monter sur des entretoises conductrices.

## Adresses de bus, résistances de tirage et terminaisons

### I2C-A

| Désignateur | Raccordé par | Adresse | Proposé | Résistances de tirage |
|---|---|---|---|---|
| obc | empilement | inconnu | - | inconnu |
| adcs | empilement | inconnu | - | inconnu |
| radio | empilement | inconnu | - | inconnu |

Jeux de résistances de tirage : 1 nécessaire(s) ; montés sur - ; état inconnu ou au choix sur obc, adcs, radio ; emplacement proposé obc.
- obc : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.
- adcs : régler sur non monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.
- radio : régler sur non monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.

### I2C-B

| Désignateur | Raccordé par | Adresse | Proposé | Résistances de tirage |
|---|---|---|---|---|
| radio | empilement | inconnu | - | inconnu |

Jeux de résistances de tirage : 1 nécessaire(s) ; montés sur - ; état inconnu ou au choix sur radio ; emplacement proposé radio.
- radio : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.

### CAN-A

| Désignateur | Raccordé par | Identifiant de nœud | Proposé | Terminaison |
|---|---|---|---|---|
| adcs | empilement | inconnu | 1 | inconnu |
| radio | empilement | inconnu | 2 | inconnu |

Terminaisons : 2 nécessaires ; montées sur - ; état inconnu ou au choix sur adcs, radio ; emplacements proposés adcs, radio.
- adcs : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.
- radio : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.

## Plan de harnais

| Harnais | De | Vers | Classe | Port | Classe d'après | Données de brochage | Clé de harnais (pièce, variante, révision, port) |
|---|---|---|---|---|---|---|---|
| W-wheels-port1 | obc | wheels | P3 | Port de nœud CAN | valeur par défaut de la catégorie | à définir ou à téléverser | cubespace.cubewheel-gen-2-cw0017/-/-/port1 |
| W-sun-port1 | obc | sun | P5 | Port de capteur analogique | valeur par défaut de la catégorie | à définir ou à téléverser | solarmems.nanossoc-d60/-/-/port1 |
| W-antenna-rf | obc | antenna | - | câble coaxial | câble coaxial | à définir ou à téléverser | isispace.ants-deployable-antenna-system/-/-/rf |
| W1 | obc | payload | P3 | Port de nœud CAN | liste de harnais de la mission | à définir ou à téléverser | mission/W1 |
| W2 | xtx | payload | P8 | Liaison de données de charge utile à haut débit | liste de harnais de la mission | à définir ou à téléverser | mission/W2 |
| W-inhibits | switches | eps | - | Les lignes des interrupteurs à retirer avant le vol, de séparation et de coupure passent par le harnais vers le système d'alimentation. Aucun adaptateur ne porte de fonction d'inhibition (décision du responsable). | décision du responsable | à définir ou à téléverser | gomspace.nanopower-p60-dock/-/-/inhibits |

### Liaison entre empilements

Liaison proposée entre empilements : l'alimentation en étoile depuis l'empilement qui porte le système d'alimentation ; I2C, CAN et la ligne d'arrêt en chaîne à travers les empilements dans l'ordre des noms, les deux terminaisons CAN aux bouts de la chaîne ; le port de mise au point depuis l'empilement de l'ordinateur vers le port d'accès.

| Harnais | Type | De | Vers | Porte |
|---|---|---|---|---|
| L-avionics-payload | chaîne de données | avionics | payload | I2C_A, I2C_B, CAN_A, CAN_B, SHUTDOWN |
| L-payload-power | chaîne de données | payload | power | I2C_A, I2C_B, CAN_A, CAN_B, SHUTDOWN |
| P-power-avionics | alimentation | power | avionics | VBAT, P5V, P3V3, GND |
| P-power-payload | alimentation | power | payload | VBAT, P5V, P3V3, GND |
| L-debug | port de mise au point | avionics | access port | DEBUG_PORT |

La liaison doit porter : CORE (broches non fixées); CAN_B (broches non fixées); SHUTDOWN (broches non fixées); DEBUG_PORT (broches non fixées).

## Masse

| Élément | Quantité | Masse unitaire (g) | Confiance |
|---|---|---|---|
| battery | 1 | 500,0 | de seconde main |
| eps | 1 | 80,0 | extrait |
| obc | 1 | inconnu | inconnu |
| adcs | 1 | inconnu | inconnu |
| mtq | 1 | inconnu | inconnu |
| radio | 1 | inconnu | inconnu |
| xtx | 1 | inconnu | inconnu |
| wheels | 3 | 60,0 | extrait |
| sun | 4 | 6,2 | extrait |
| antenna | 1 | 89,0 | extrait |
| tray | 1 | inconnu | inconnu |
| Adaptateurs (3) | 3 | 25,0 | supposé |
| Charge utile | 1 | 2500,0 | - |
| Provision pour harnais et visserie | - | 172,4 | supposé |
| **Total** | - | **3621,2** | borne inférieure |

| Par rapport à | Limite (kg) | Marge (kg) | Convient | Confiance |
|---|---|---|---|---|
| CubeSat Design Specification Rev 14.1 | 12,00 | 8,379 | inconnu (borne inférieure 3,621 kg) | confirmé |
| Exolaunch EXOpod Nova, emplacement 6U | 14,00 | 10,379 | inconnu (borne inférieure 3,621 kg) | confirmé |
| Exolaunch EXOpod Nova, emplacement 6U XL | 16,00 | 12,379 | inconnu (borne inférieure 3,621 kg) | confirmé |
| Déployeur DoubleWide de Voyager (Nanoracks), 6U, déploiement depuis l'ISS | 12,00 | 8,379 | inconnu (borne inférieure 3,621 kg) | de seconde main |
| JAXA J-SSOD, W6U de 340,5 mm, déploiement depuis l'ISS | 10,20 | 6,579 | inconnu (borne inférieure 3,621 kg) | confirmé |
| JAXA J-SSOD, W6U de 366,0 mm, déploiement depuis l'ISS | 10,80 | 7,179 | inconnu (borne inférieure 3,621 kg) | confirmé |
| Distributeur CSD de Rocket Lab (Planetary Systems), 6U | inconnu | - | inconnu | inconnu |
| ISISPACE DuoPack, 6U | 12,00 | 8,379 | inconnu (borne inférieure 3,621 kg) | de seconde main |

### Centre de gravité

Estimation depuis le centre géométrique, X, Y, Z en mm : 28,8, 0,0, 55,9.

Estimation du centre de gravité : chaque carte d'empilement est une masse ponctuelle au milieu de son emplacement, sur l'axe de la colonne de son empilement ; la position 1 se trouve à l'extrémité -Z de la longueur utilisable ; la charge utile se trouve à l'extrémité +Z ; un équipement hors des empilements sans position connue est placé au centre géométrique. C'est une première estimation, à remplacer par les propriétés de masse issues de la CAO.

| Par rapport à | Limite de part et d'autre (mm) | Convient |
|---|---|---|
| cds | 45,0, 20,0, 70,0 | oui |
| exolaunch-nova | 45,0, 20,0, 70,0 | oui |
| exolaunch-nova-xl | 45,0, 20,0, 70,0 | oui |
| nanoracks-doublewide | 50,0, 30,0, 80,0 | oui |
| jssod-w6u-340 | inconnu | inconnu |
| jssod-w6u-366 | inconnu | inconnu |
| csd | inconnu | inconnu |
| isispace | inconnu | inconnu |

## Puissance par mode

Puissance consommée par mode, d'après la table des modes de la mission et, là où elle ne dit rien, d'après la charge donnée par la fiche de chaque pièce. La production et le dimensionnement de la batterie relèvent de l'analyse de puissance.

| Mode | Fraction de temps | battery | eps | obc | adcs | mtq | radio | xtx | wheels | sun | payload | Total (W) | Bus batterie (A / limite) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Survie | 0,05 | 0,10 | 0,50 | 0,40 | 0,50 | 0,20 | 0,30 | 0,00 | 0,00 | 0,80 | ? | 2,80 + | - |
| Nominal | 0,70 | 0,10 | 0,50 | 0,40 | 0,80 | 0,60 | 0,30 | 0,00 | 2,70 | 0,80 | ? | 6,20 + | - |
| Prise de vue | 0,15 | 0,10 | 0,50 | 0,40 | 0,90 | 0,60 | 0,30 | 0,00 | 4,50 | 0,80 | 8,00 | 16,10 | - |
| Vidage | 0,10 | 0,10 | 0,50 | 0,40 | 0,90 | 0,60 | 4,00 | 12,00 | 4,50 | 0,80 | ? | 23,80 + | - |

Moyenne orbitale : 9,28 W.

Le courant du bus batterie est vérifié par rapport à 2,0 A par broche d'empilement (supposé).

## Charge utile face au contrat 6u-gc-b

| Élément | Charge utile | Contrat | Convient |
|---|---|---|---|
| masse de la charge utile | 2500 | 4000 | oui |
| enveloppe de la charge utile | [190, 96, 150] | [200, 96, 150] | oui |
| interfaces de données (classes de port) | ['P3', 'P8'] | ['P1', 'P2', 'P3', 'P7', 'P8'] | oui |
| classe thermique | T2 | T2 | oui |
| plus forte puissance de la charge utile dans un mode, face au total en moyenne orbitale du contrat | 8.0 | 12.0 | inconnu |

## Classes thermiques

Les capacités T0, T1 et T3 sont des valeurs supposées. Elles reposent sur une conductance de liaison d'empilement qui n'a pas été mesurée pour l'entretoise de la gamme ; les valeurs publiées vont de 0,05 à 1,04 W/K. Considérer un résultat favorable comme provisoire tant que la liaison n'a pas été mesurée sous vide.

La dissipation est la moyenne orbitale de chaque équipement.

### Empilement power

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| battery | inconnu | 0,10 | - | - |
| eps | inconnu | 0,50 | - | - |

### Empilement avionics

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| obc | inconnu | 0,40 | - | - |
| adcs | inconnu | 0,81 | - | - |
| mtq | inconnu | 0,58 | - | - |
| radio | inconnu | 0,67 | - | - |

### Empilement payload

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| xtx | inconnu | 1,20 | - | - |

### Équipements hors des empilements

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| wheels | inconnu | 3,02 | - | - |
| sun | inconnu | 0,80 | - | - |
| antenna | inconnu | inconnu | - | - |

## Classes de mise à la masse

Un seul point de référence de masse, sur le système d'alimentation, relié à la structure par une tresse. Toute autre carte ou tout autre équipement est isolé de la structure ou relié à elle par une résistance et un condensateur.

| Classe | Équipements |
|---|---|
| inconnue | battery, eps, obc, adcs, mtq, radio, xtx, wheels, sun, antenna |

## Statut d'exportation

Les conceptions de référence évitent les pièces soumises à un permis d'exportation : propulsion, récepteurs GNSS soumis à permis et viseurs d'étoiles de 20 secondes d'arc ou mieux. De telles pièces peuvent figurer dans une mission ; elles sont signalées ici, et seules les valeurs publiées par le fabricant sont enregistrées pour elles.

Aucune pièce n'est signalée.

> Les renseignements de ce rapport en matière de réglementation, de licences et d'exportation ne sont pas garantis et doivent être vérifiés auprès de l'autorité concernée.

## Complétude

**La conception est INCOMPLÈTE : 107 élément(s) à définir ou à téléverser pour 11 pièce(s).**

- **gomspace.nanopower-bpx** (battery)
  - brochages: définir ou téléverser : brochages des autres connecteurs ; document : NanoPower BPX Datasheet ; à demander au fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : NanoPower BPX Datasheet ; à demander au fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : NanoPower BPX Datasheet ; à demander au fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : NanoPower BPX Datasheet ; à demander au fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : NanoPower BPX Datasheet ; à demander au fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : NanoPower BPX Datasheet ; à demander au fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : NanoPower BPX Datasheet ; à demander au fabricant
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **gomspace.nanopower-p60-dock** (eps)
  - brochages: définir ou téléverser : brochage du connecteur d'empilement ; document : Option Sheet NanoPower P60 Dock ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : Option Sheet NanoPower P60 Dock ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : Option Sheet NanoPower P60 Dock ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : Option Sheet NanoPower P60 Dock ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : Option Sheet NanoPower P60 Dock ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : Option Sheet NanoPower P60 Dock ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : Option Sheet NanoPower P60 Dock ; publié sur le site du fabricant
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **spacelab.obdh2** (obc)
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : SpaceLab UFSC OBDH 2.0 repository ; dans le dépôt ouvert de la conception
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : SpaceLab UFSC OBDH 2.0 repository ; dans le dépôt ouvert de la conception
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : SpaceLab UFSC OBDH 2.0 repository ; dans le dépôt ouvert de la conception
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : SpaceLab UFSC OBDH 2.0 repository ; dans le dépôt ouvert de la conception
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : SpaceLab UFSC OBDH 2.0 repository ; dans le dépôt ouvert de la conception
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : SpaceLab UFSC OBDH 2.0 repository ; dans le dépôt ouvert de la conception
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : adresse I2C (buses[].address)
  - définir ou téléverser : masse (mechanical.mass)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **acubesat.obc-adcs.v2-5** (adcs)
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : AcubeSAT (SpaceDot) OBC/ADCS board repository ; dans le dépôt ouvert de la conception
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : AcubeSAT (SpaceDot) OBC/ADCS board repository ; dans le dépôt ouvert de la conception
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : AcubeSAT (SpaceDot) OBC/ADCS board repository ; dans le dépôt ouvert de la conception
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : AcubeSAT (SpaceDot) OBC/ADCS board repository ; dans le dépôt ouvert de la conception
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : AcubeSAT (SpaceDot) OBC/ADCS board repository ; dans le dépôt ouvert de la conception
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : AcubeSAT (SpaceDot) OBC/ADCS board repository ; dans le dépôt ouvert de la conception
  - définir ou téléverser : le rail de l'épine dorsale (5 V, 3,3 V ou bus batterie) qui alimente chaque broche d'alimentation de la carte (fonctions P5V, P3V3 ou VBAT à la place de P_OTHER dans le brochage)
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : adresse I2C (buses[].address)
  - définir ou téléverser : masse (mechanical.mass)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **isispace.imtq-v2** (mtq)
  - brochages: définir ou téléverser : brochage du connecteur d'empilement ; document : iMTQv2 Option Sheet ISIS.iMTQv2.OS.001 ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : iMTQv2 Option Sheet ISIS.iMTQv2.OS.001 ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : iMTQv2 Option Sheet ISIS.iMTQv2.OS.001 ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : iMTQv2 Option Sheet ISIS.iMTQv2.OS.001 ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : iMTQv2 Option Sheet ISIS.iMTQv2.OS.001 ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : iMTQv2 Option Sheet ISIS.iMTQv2.OS.001 ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : iMTQv2 Option Sheet ISIS.iMTQv2.OS.001 ; publié sur le site du fabricant
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : masse (mechanical.mass)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **libre-space.satnogs-comms.v0-3** (radio)
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : Libre Space Foundation SatNOGS COMMS repository ; dans le dépôt ouvert de la conception
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : Libre Space Foundation SatNOGS COMMS repository ; dans le dépôt ouvert de la conception
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : Libre Space Foundation SatNOGS COMMS repository ; dans le dépôt ouvert de la conception
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : Libre Space Foundation SatNOGS COMMS repository ; dans le dépôt ouvert de la conception
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : Libre Space Foundation SatNOGS COMMS repository ; dans le dépôt ouvert de la conception
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : Libre Space Foundation SatNOGS COMMS repository ; dans le dépôt ouvert de la conception
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : adresse I2C (buses[].address)
  - définir ou téléverser : masse (mechanical.mass)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **endurosat.x-band-transmitter-2019** (xtx)
  - brochages: définir ou téléverser : brochage du connecteur d'empilement ; document : EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : EnduroSat X-band Transmitter Datasheet, reproduced in UPC thesis annex ; publié sur le site du fabricant
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : masse (mechanical.mass)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **cubespace.cubewheel-gen-2-cw0017** (wheels)
  - brochages: définir ou téléverser : brochages des autres connecteurs ; document : CubeSpace Gen 2 actuators brochure ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : CubeSpace Gen 2 actuators brochure ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : CubeSpace Gen 2 actuators brochure ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : CubeSpace Gen 2 actuators brochure ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : CubeSpace Gen 2 actuators brochure ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : CubeSpace Gen 2 actuators brochure ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : CubeSpace Gen 2 actuators brochure ; publié sur le site du fabricant
  - définir ou téléverser : ports de l'équipement avec leur classe de port et leur connecteur (ports)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **solarmems.nanossoc-d60** (sun)
  - brochages: définir ou téléverser : brochages des autres connecteurs ; document : nanoSSOC-D60 Technical Specification, Interfaces & Operation ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : nanoSSOC-D60 Technical Specification, Interfaces & Operation ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : nanoSSOC-D60 Technical Specification, Interfaces & Operation ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : nanoSSOC-D60 Technical Specification, Interfaces & Operation ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : nanoSSOC-D60 Technical Specification, Interfaces & Operation ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : nanoSSOC-D60 Technical Specification, Interfaces & Operation ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : nanoSSOC-D60 Technical Specification, Interfaces & Operation ; publié sur le site du fabricant
  - définir ou téléverser : ports de l'équipement avec leur classe de port et leur connecteur (ports)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **isispace.ants-deployable-antenna-system** (antenna)
  - brochages: définir ou téléverser : brochages des autres connecteurs ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **gencube.mech.unit-tray** (tray)
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : document non identifié ; moyen d'obtention inconnu (La liaison électrique de l'adaptateur à la structure reste à définir avec la conception.)
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : document non identifié ; moyen d'obtention inconnu (Pas encore conçu.)
  - définir ou téléverser : masse (mechanical.mass)

## Tous les constats

- [avertissement] (général) Le profil GC-B ne fixe pas encore la classe de batterie ; la tension et le courant du bus batterie n'ont donc pas été vérifiés. Passer --battery-class pour en essayer une.
- [avertissement] (adaptateurs) eps : aucun brochage d'empilement n'est chargé ; aucune réalisation d'adaptateur ne peut donc être proposée. Téléverser le brochage.
- [avertissement] (adaptateurs) adcs : aucune entrée d'alimentation n'atteint un rail de l'épine dorsale avec cette réalisation d'adaptateur. Ses broches d'alimentation restent ouvertes et la fiche n'indique pas quel rail les alimente : H1-47 (EPS_3V3_ADCS), H1-48 (EPS_3V3_SU), H1-49 (EPS_3V3_OBC), H1-50 (EPS_3V3_RW), H1-52 (EPS_5V_SU), H2-47 (EPS_5V_PANELS), H2-48 (EPS_5V_ADM), H2-49 (EPS_12V_SU), H2-51 (EPS_5V_ADM). La conception est incomplète tant que ce point n'est pas défini.
- [avertissement] (adaptateurs) mtq : aucun brochage d'empilement n'est chargé ; aucune réalisation d'adaptateur ne peut donc être proposée. Téléverser le brochage.
- [avertissement] (adaptateurs) Empilement avionics : l'empilement nu présente 12 erreur(s) de broche. Les adaptateurs proposés laissent ces broches ouvertes ; aucune carte nue ne doit être empilée avant le montage de son adaptateur.
- [avertissement] (adaptateurs) xtx : aucun brochage d'empilement n'est chargé ; aucune réalisation d'adaptateur ne peut donc être proposée. Téléverser le brochage.
- [avertissement] (bus) I2C-A : l'adresse I2C de obc n'est pas enregistrée.
- [avertissement] (bus) I2C-A : l'adresse I2C de adcs n'est pas enregistrée.
- [avertissement] (bus) I2C-A : l'adresse I2C de radio n'est pas enregistrée.
- [avertissement] (bus) I2C-A : 0 jeu(x) de résistances de tirage monté(s) de façon sûre (-), 1 nécessaire(s) ; état inconnu ou au choix sur obc, adcs, radio. Emplacement proposé : obc.
- [avertissement] (bus) I2C-B : l'adresse I2C de radio n'est pas enregistrée.
- [avertissement] (bus) I2C-B : 0 jeu(x) de résistances de tirage monté(s) de façon sûre (-), 1 nécessaire(s) ; état inconnu ou au choix sur radio. Emplacement proposé : radio.
- [avertissement] (bus) CAN-A : 0 terminaison(s) montée(s) de façon sûre (-), 2 nécessaires ; état inconnu ou au choix sur adcs, radio. Emplacements proposés : adcs, radio.
- [avertissement] (harnais) Le profil GC-B n'a pas fixé le connecteur et les broches de la liaison entre empilements pour : CORE, CAN_B, SHUTDOWN, DEBUG_PORT. Le harnais de liaison est un plan et pas encore une réalisation.
- [avertissement] (bilans) Le total de masse est une borne inférieure : 6 pièce(s) sans masse enregistrée (obc, adcs, mtq, radio, xtx, tray).
- [avertissement] (bilans) Masse par rapport à la limite de 12,0 kg : inconnu. 3,62 kg est une borne inférieure tant que des masses manquent ; les définir ou les téléverser.
- [avertissement] (bilans) La mission n'indique pas la puissance de la charge utile pour le ou les modes safe, nominal, downlink ; elle y est comptée comme inconnue, et les totaux sont des bornes inférieures. La définir dans le tableau des modes, 0 W compris.
- [avertissement] (bilans) Les totaux de puissance sont des bornes inférieures : aucune charge n'est connue pour payload.
- [avertissement] (thermique) Aucune classe thermique n'est enregistrée pour adcs, antenna, battery, eps, mtq, obc, radio, sun, wheels, xtx ; ils sont exclus des sommes thermiques.
- [avertissement] (mise à la masse) Classe de mise à la masse inconnue pour battery, eps, obc, adcs, mtq, radio, xtx, wheels, sun, antenna. Mesurer la résistance et la capacité entre trous et 0 V au contrôle de réception, puis enregistrer la classe.
- [avertissement] (complétude) La conception repose sur des données manquantes : 107 élément(s) à définir ou à téléverser pour 11 pièce(s).
- [note] (empilement) Empilement avionics : l'ordre de la mission (obc, adcs, mtq, radio) est employé. L'ordre selon la règle serait adcs, obc, mtq, radio.
- [note] (empilement) Bilan de hauteur : 164,6 mm employés sur 346,0 mm utilisables.
- [note] (bus) CAN-A : adcs n'a pas d'identifiant de nœud enregistré ; identifiant proposé 1.
- [note] (bus) CAN-A : radio n'a pas d'identifiant de nœud enregistré ; identifiant proposé 2.
- [note] (bilans) Placés au centre géométrique pour l'estimation du centre de gravité, faute de position : wheels, sun, antenna.
- [note] (charge utile) Les valeurs du contrat 6u-gc-b sont provisoires et marquées comme supposées ; les analyses les remplaceront.
- [note] (exportation) Aucune pièce de la mission n'appartient à une catégorie citée par la décision sur l'exportation ni n'est marquée comme contrôlée.

---

Les renseignements de ce rapport en matière de réglementation, de licences et d'exportation ne sont pas garantis et doivent être vérifiés auprès de l'autorité concernée.
