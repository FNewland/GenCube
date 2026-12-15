# Rapport de conception : GenCube reference 1U

Mission `ref-1u-gc-a`, taille 1U, profil GC-A, référence 0.1 du 2026-12-15.

**État.** La conception est INCOMPLÈTE : 48 élément(s) à définir ou à téléverser pour 6 pièce(s).

Constats : 0 erreur(s), 15 avertissement(s), 5 remarque(s).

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
| eps | GomSpace NanoPower P31u | eps | main / 1 | - | public |
| obc | SpaceLab UFSC OBDH 2.0 | obc | main / 2 | - | public |
| radio | Libre Space Foundation SatNOGS COMMS | uhf_radio | main / 3 | - | public |
| antenna | ISISPACE AntS deployable antenna system | antenna | +Z end | - | public |
| end-adapter | GenCube End adapter plate | mechanical_adapter | stack end, nut side | - | public |
| end-adapter-fixed | GenCube End adapter plate | mechanical_adapter | stack end, fixed side | - | public |

## Ordre d'empilement et plan des emplacements

### Empilement main

Ordre donné par la mission : eps, obc, radio. Ordre selon la règle : eps, obc, radio.

| Position | Désignateur | Pas | Hauteur d'après | Adaptateur | Hauteur (mm) | Depuis l'extrémité de référence (mm) |
|---|---|---|---|---|---|---|
| 1 | eps | 1 | un pas, supposé | pas d'adaptateur | 15,00 | 5,00 |
| 2 | obc | 1 | un pas, supposé | carte vierge d'ordinateur | 28,60 | 20,00 |
| 3 | radio | 1 | un pas, supposé | carte vierge de charge | 28,60 | 48,60 |

Longueur de l'empilement : 71,80 mm entre les faces intérieures des adaptateurs d'extrémité, dans la colonne 0. La vérification mécanique (gencube mech check-stack) donne la même longueur.

Longueur de rail 113,5 mm, longueur utilisable à l'intérieur 93,5 mm, longueur de la charge utile 15,0 mm.

| Colonne | Empilements (mm) | Charge utile (mm) | Marge (mm) | Convient |
|---|---|---|---|---|
| 0 | 71,80 | 15,0 | 6,70 | oui |

## Contrôle d'empilement des cartes nues

### Empilement main

Broches employées : utilisée par une seule carte: 38, conflit: 7, accord: 8.

- [erreur] H1-7 : signaux différents. obc a GPIO (GPIO_0), radio a UART_RX (UART_C_FROM_BUS).
- [erreur] H1-8 : signaux différents. obc a GPIO (GPIO_1), radio a UART_RX (UART_D_FROM_BUS).
- [erreur] H1-9 : signaux différents. obc a GPIO (GPIO_2), radio a SPI_CS (SPI_A_CS).
- [erreur] H1-11 : signaux différents. obc a GPIO (GPIO_3), radio a SPI_SCK (SPI_A_CLK).
- [erreur] H1-12 : signaux différents. obc a GPIO (GPIO_7), radio a SPI_MISO (SPI_A_MISO).
- [erreur] H2-11 : alimentation contre signal. obc a SPI_MOSI (SPI_0_MOSI), radio a VBAT (VBAT_2).
- [erreur] H2-12 : alimentation contre signal. obc a SPI_SCK (SPI_0_CLK), radio a VBAT (VBAT_1).
- [avertissement] eps : aucun brochage d'empilement n'est chargé ; ses broches n'ont pas été contrôlées.
- [note] obc a besoin d'un adaptateur (carte vierge d'ordinateur) : 30 broche(s) à laisser ouverte(s), dont 7 dangereuse(s).
- [note] radio a besoin d'un adaptateur (carte vierge de charge) : 18 broche(s) à laisser ouverte(s), dont 7 dangereuse(s).

Le contrôle ci-dessus porte sur les cartes telles que livrées, empilées sans adaptateur. Les réalisations d'adaptateur ci-dessous laissent ouverte chaque broche en conflit.

## Réalisations d'adaptateur

| Désignateur | Carte vierge | État | Broches reliées | Broches ouvertes | Broches à risque | Liaisons | À confirmer |
|---|---|---|---|---|---|---|---|
| eps | pas d'adaptateur | brochage nécessaire | - | - | - | - | - |
| obc | carte vierge d'ordinateur | réalisation proposée | 10 | 30 | H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12 | H1-45->H2-27 (L1), H1-46->H2-28 (L2) | - |
| radio | carte vierge de charge | réalisation proposée | 12 | 18 | H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12 | - | - |

### Adaptateur de obc (`spacelab.obdh2.gc-a`)

Reliées (fonction et broche de l'épine dorsale, puis broche de la carte si elle diffère) : I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46, P3V3 H2-27->H1-45, P3V3 H2-28->H1-46
Laissées ouvertes : H1-7, H1-8, H1-9, H1-11, H1-12, H1-17, H1-18, H1-19, H1-20, H1-29, H1-30, H1-31, H1-32, H1-35, H1-37, H1-39, H1-40, H1-45, H1-46, H2-3, H2-4, H2-8, H2-11, H2-12, H2-13, H2-14, H2-35, H2-36, H2-49, H2-51
Sortie vers le harnais, classe de port P1, connecteur - : H2-49, H2-51
Broches ouvertes qui pourraient être sorties, par classe de port : P4: H1-17, H1-19; P8: H1-35, H1-37, H1-39, H1-40, H2-11, H2-12, H2-13, H2-14

Contrôles avant la première mise sous tension :

1. Vérifier le brochage de la carte par rapport au document du fabricant avant de fabriquer l'adaptateur.
2. Essai de continuité : chaque broche bloquée ouverte, chaque broche reliée connectée, aucun court-circuit entre voisines.
3. Avant de monter la carte du catalogue : alimenter l'empilement avec l'adaptateur seul et mesurer le 5 V, le 3,3 V et le bus batterie sur les broches de l'adaptateur côté carte. Toute broche non reliée doit être ouverte.
4. Mesurer que chaque broche à risque est ouverte entre le côté carte et le côté épine dorsale : H1-7, H1-8, H1-9, H1-11, H1-12, H2-11, H2-12.
5. Vérifier la continuité de chaque liaison et l'isolement du côté non relié : H1-45->H2-27, H1-46->H2-28.
6. Hors tension, mesurer la résistance entre SDA et le 3,3 V, puis entre SCL et le 3,3 V, sur l'empilement assemblé ; elle doit correspondre à un seul jeu de résistances de tirage.
7. Mesurer la résistance et la capacité entre les trous de fixation de la carte et le 0 V avant de la monter sur des entretoises conductrices.
8. Vérifier chaque broche de sortie vers le harnais par rapport à la définition de la classe de port avant de brancher un équipement.

### Adaptateur de radio (`libre-space.satnogs-comms.v0-3.gc-a`)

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
| radio | empilement | inconnu | - | inconnu |

Jeux de résistances de tirage : 1 nécessaire(s) ; montés sur - ; état inconnu ou au choix sur obc, radio ; emplacement proposé obc.
- obc : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.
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
| radio | empilement | inconnu | 1 | inconnu |

Terminaisons : 2 nécessaires ; montées sur - ; état inconnu ou au choix sur radio ; emplacements proposés radio.
- radio : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.

## Plan de harnais

| Harnais | De | Vers | Classe | Port | Classe d'après | Données de brochage | Clé de harnais (pièce, variante, révision, port) |
|---|---|---|---|---|---|---|---|
| W-antenna-rf | radio | antenna | - | câble coaxial | câble coaxial | à définir ou à téléverser | isispace.ants-deployable-antenna-system/-/-/rf |
| W1 | obc | payload | P1 | Port I2C pour petit capteur ou actionneur | liste de harnais de la mission | à définir ou à téléverser | mission/W1 |
| W-inhibits | switches | eps | - | Les lignes des interrupteurs à retirer avant le vol, de séparation et de coupure passent par le harnais vers le système d'alimentation. Aucun adaptateur ne porte de fonction d'inhibition (décision du responsable). | décision du responsable | à définir ou à téléverser | gomspace.nanopower-p31u/-/-/inhibits |

## Masse

| Élément | Quantité | Masse unitaire (g) | Confiance |
|---|---|---|---|
| eps | 1 | 100,0 | de seconde main |
| obc | 1 | inconnu | inconnu |
| radio | 1 | inconnu | inconnu |
| antenna | 1 | 89,0 | extrait |
| end-adapter | 1 | 45,8 | calculé |
| end-adapter-fixed | 1 | 45,9 | calculé |
| Adaptateurs (2) | 2 | 25,0 | supposé |
| Charge utile | 1 | 200,0 | - |
| Provision pour harnais et visserie | - | 26,5 | supposé |
| **Total** | - | **557,2** | borne inférieure |

| Par rapport à | Limite (kg) | Marge (kg) | Convient | Confiance |
|---|---|---|---|---|
| CubeSat Design Specification Rev 14.1 | 2,00 | 1,443 | inconnu (borne inférieure 0,557 kg) | confirmé |
| Exolaunch EXOpod Nova, emplacement 1U | 2,50 | 1,943 | inconnu (borne inférieure 0,557 kg) | confirmé |
| Voyager (Nanoracks) NRCSD, 1U, déploiement depuis l'ISS | 2,40 | 1,843 | inconnu (borne inférieure 0,557 kg) | confirmé |
| JAXA J-SSOD, 1U, déploiement depuis l'ISS | 1,33 | 0,773 | inconnu (borne inférieure 0,557 kg) | confirmé |
| ISISPACE ISIPOD, 1U | 2,00 | 1,443 | inconnu (borne inférieure 0,557 kg) | de seconde main |

### Centre de gravité

Estimation depuis le centre géométrique, X, Y, Z en mm : 0,0, 0,0, 8,1.

Estimation du centre de gravité : chaque carte d'empilement est une masse ponctuelle au milieu de son emplacement, sur l'axe de la colonne de son empilement ; la position 1 se trouve à l'extrémité -Z de la longueur utilisable ; la charge utile se trouve à l'extrémité +Z ; un équipement hors des empilements sans position connue est placé au centre géométrique. C'est une première estimation, à remplacer par les propriétés de masse issues de la CAO.

| Par rapport à | Limite de part et d'autre (mm) | Convient |
|---|---|---|
| cds | 20,0, 20,0, 20,0 | oui |
| exolaunch-nova | 20,0, 20,0, 20,0 | oui |
| nanoracks-nrcsd | 20,0, 20,0, 20,0 | oui |
| jssod | inconnu | inconnu |
| isispace | inconnu | inconnu |

## Puissance par mode

Puissance consommée par mode, d'après la table des modes de la mission et, là où elle ne dit rien, d'après la charge donnée par la fiche de chaque pièce. La production et le dimensionnement de la batterie relèvent de l'analyse de puissance.

| Mode | Fraction de temps | eps | obc | radio | payload | Total (W) | Bus batterie (A / limite) |
|---|---|---|---|---|---|---|---|
| Survie | 0,10 | 0,20 | 0,30 | 0,30 | ? | 0,80 + | 0,13 / 4,0 |
| Nominal | 0,80 | 0,20 | 0,40 | 0,30 | 0,40 | 1,30 | 0,22 / 4,0 |
| Vidage | 0,10 | 0,20 | 0,40 | 4,00 | ? | 4,60 + | 0,77 / 4,0 |

Moyenne orbitale : 1,58 W.

Le courant du bus batterie est vérifié par rapport à 2,0 A par broche d'empilement (supposé).

## Charge utile face au contrat 1u-gc-a

| Élément | Charge utile | Contrat | Convient |
|---|---|---|---|
| masse de la charge utile | 200 | 300 | oui |
| enveloppe de la charge utile | [90, 96, 15] | [90, 96, 40] | oui |
| puissance sur le rail 3,3 V | 0.4 | 0.5 | oui |
| interfaces de données (classes de port) | ['P1'] | ['P1', 'P3', 'P7'] | oui |
| classe thermique | T0 | T0 | oui |
| plus forte puissance de la charge utile dans un mode, face au total en moyenne orbitale du contrat | 0.4 | 1.5 | inconnu |

## Classes thermiques

Les capacités T0, T1 et T3 sont des valeurs supposées. Elles reposent sur une conductance de liaison d'empilement qui n'a pas été mesurée pour l'entretoise de la gamme ; les valeurs publiées vont de 0,05 à 1,04 W/K. Considérer un résultat favorable comme provisoire tant que la liaison n'a pas été mesurée sous vide.

La dissipation est la moyenne orbitale de chaque équipement.

### Empilement main

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| eps | inconnu | 0,20 | - | - |
| obc | inconnu | 0,39 | - | - |
| radio | inconnu | 0,67 | - | - |

### Équipements hors des empilements

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| antenna | inconnu | inconnu | - | - |

## Classes de mise à la masse

Un seul point de référence de masse, sur le système d'alimentation, relié à la structure par une tresse. Toute autre carte ou tout autre équipement est isolé de la structure ou relié à elle par une résistance et un condensateur.

| Classe | Équipements |
|---|---|
| inconnue | eps, obc, radio, antenna |

## Statut d'exportation

Les conceptions de référence évitent les pièces soumises à un permis d'exportation : propulsion, récepteurs GNSS soumis à permis et viseurs d'étoiles de 20 secondes d'arc ou mieux. De telles pièces peuvent figurer dans une mission ; elles sont signalées ici, et seules les valeurs publiées par le fabricant sont enregistrées pour elles.

Aucune pièce n'est signalée.

> Les renseignements de ce rapport en matière de réglementation, de licences et d'exportation ne sont pas garantis et doivent être vérifiés auprès de l'autorité concernée.

## Complétude

**La conception est INCOMPLÈTE : 48 élément(s) à définir ou à téléverser pour 6 pièce(s).**

- **gomspace.nanopower-p31u** (eps)
  - brochages: définir ou téléverser : brochage du connecteur d'empilement ; document : NanoPower P31u Datasheet ; à demander au fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : NanoPower P31u Datasheet ; à demander au fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : NanoPower P31u Datasheet ; à demander au fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : NanoPower P31u Datasheet ; à demander au fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : NanoPower P31u Datasheet ; à demander au fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : NanoPower P31u Datasheet ; à demander au fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : NanoPower P31u Datasheet ; à demander au fabricant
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
- **isispace.ants-deployable-antenna-system** (antenna)
  - brochages: définir ou téléverser : brochages des autres connecteurs ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : Antenna System Datasheet ISIS-ANTS-DSH-0001 + Option Sheet ISIS-ANTS-OS-0001 ; publié sur le site du fabricant
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **gencube.mech.end-adapter.generic-midside-4xm3** (end-adapter)
  - mise à la masse: définir ou téléverser : bonding_resistance ; document : document non identifié ; non documenté ; à mesurer sur l'équipement (Résistance de liaison de cette pièce à la structure, en quatre fils, sur le premier matériel (objectif 2,5 mohm par joint, 20 mohm jusqu'au point de référence de masse).)
  - plan mécanique: définir ou téléverser : stack_mount_holes ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Coordonnées, diamètre et filetage des trous qui reçoivent les tiges ou entretoises de l'empilement dans les nervures d'extrémité ou la plaque de base)
  - plan mécanique: définir ou téléverser : internal_envelope ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Enveloppe intérieure par module et longueur d'empilement utilisable entre les cadres d'extrémité)
  - plan mécanique: définir ou téléverser : rod_data ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Filetage, longueur et matériau des tiges, couple de serrage et consignes de freinage du fabricant)
- **gencube.mech.end-adapter.generic-midside-4xm3.tapped** (end-adapter-fixed)
  - mise à la masse: définir ou téléverser : bonding_resistance ; document : document non identifié ; non documenté ; à mesurer sur l'équipement (Résistance de liaison de cette pièce à la structure, en quatre fils, sur le premier matériel (objectif 2,5 mohm par joint, 20 mohm jusqu'au point de référence de masse).)
  - plan mécanique: définir ou téléverser : stack_mount_holes ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Coordonnées, diamètre et filetage des trous qui reçoivent les tiges ou entretoises de l'empilement dans les nervures d'extrémité ou la plaque de base)
  - plan mécanique: définir ou téléverser : internal_envelope ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Enveloppe intérieure par module et longueur d'empilement utilisable entre les cadres d'extrémité)
  - plan mécanique: définir ou téléverser : rod_data ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Filetage, longueur et matériau des tiges, couple de serrage et consignes de freinage du fabricant)

## Tous les constats

- [avertissement] (adaptateurs) eps : aucun brochage d'empilement n'est chargé ; aucune réalisation d'adaptateur ne peut donc être proposée. Téléverser le brochage.
- [avertissement] (adaptateurs) Empilement main : l'empilement nu présente 7 erreur(s) de broche. Les adaptateurs proposés laissent ces broches ouvertes ; aucune carte nue ne doit être empilée avant le montage de son adaptateur.
- [avertissement] (bus) I2C-A : l'adresse I2C de obc n'est pas enregistrée.
- [avertissement] (bus) I2C-A : l'adresse I2C de radio n'est pas enregistrée.
- [avertissement] (bus) I2C-A : 0 jeu(x) de résistances de tirage monté(s) de façon sûre (-), 1 nécessaire(s) ; état inconnu ou au choix sur obc, radio. Emplacement proposé : obc.
- [avertissement] (bus) I2C-B : l'adresse I2C de radio n'est pas enregistrée.
- [avertissement] (bus) I2C-B : 0 jeu(x) de résistances de tirage monté(s) de façon sûre (-), 1 nécessaire(s) ; état inconnu ou au choix sur radio. Emplacement proposé : radio.
- [avertissement] (bus) CAN-A : 0 terminaison(s) montée(s) de façon sûre (-), 2 nécessaires ; état inconnu ou au choix sur radio. Emplacements proposés : radio.
- [avertissement] (bilans) Le total de masse est une borne inférieure : 2 pièce(s) sans masse enregistrée (obc, radio).
- [avertissement] (bilans) Masse par rapport à la limite de 2,00 kg : inconnu. 0,56 kg est une borne inférieure tant que des masses manquent ; les définir ou les téléverser.
- [avertissement] (bilans) La mission n'indique pas la puissance de la charge utile pour le ou les modes safe, downlink ; elle y est comptée comme inconnue, et les totaux sont des bornes inférieures. La définir dans le tableau des modes, 0 W compris.
- [avertissement] (bilans) Les totaux de puissance sont des bornes inférieures : aucune charge n'est connue pour payload.
- [avertissement] (thermique) Aucune classe thermique n'est enregistrée pour antenna, eps, obc, radio ; ils sont exclus des sommes thermiques.
- [avertissement] (mise à la masse) Classe de mise à la masse inconnue pour eps, obc, radio, antenna. Mesurer la résistance et la capacité entre trous et 0 V au contrôle de réception, puis enregistrer la classe.
- [avertissement] (complétude) La conception repose sur des données manquantes : 48 élément(s) à définir ou à téléverser pour 6 pièce(s).
- [note] (empilement) Bilan de hauteur : 86,8 mm employés sur 93,5 mm utilisables.
- [note] (bus) CAN-A : radio n'a pas d'identifiant de nœud enregistré ; identifiant proposé 1.
- [note] (bilans) Placés au centre géométrique pour l'estimation du centre de gravité, faute de position : antenna, end-adapter, end-adapter-fixed.
- [note] (charge utile) Les valeurs du contrat 1u-gc-a sont provisoires et marquées comme supposées ; les analyses les remplaceront.
- [note] (exportation) Aucune pièce de la mission n'appartient à une catégorie citée par la décision sur l'exportation ni n'est marquée comme contrôlée.

---

Les renseignements de ce rapport en matière de réglementation, de licences et d'exportation ne sont pas garantis et doivent être vérifiés auprès de l'autorité concernée.
