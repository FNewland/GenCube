# Rapport de conception : GenCube reference 3U

Mission `ref-3u-gc-a`, taille 3U, profil GC-A, référence 0.1 du 2026-12-15.

**État.** La conception est INCOMPLÈTE : 78 élément(s) à définir ou à téléverser pour 10 pièce(s).

Constats : 0 erreur(s), 17 avertissement(s), 6 remarque(s).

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
| eps | ISISPACE ICEPS2 / iEPS (compact EPS) | eps | main / 1 | - | public |
| obc | AcubeSAT (SpaceDot) OBC/ADCS board | obc | main / 2 | - | public |
| mtq | ISISPACE iMTQ v2 | magnetorquer | main / 3 | - | public |
| radio | Libre Space Foundation SatNOGS COMMS | uhf_radio | main / 4 | - | public |
| sun | SolarMEMS nanoSSOC-D60 | sun_sensor | side panels | - | public |
| antenna | ISISPACE AntS deployable antenna system | antenna | +Z end | - | public |
| tray | GenCube Unit tray | mechanical_adapter | payload bay | - | public |
| end-adapter | GenCube End adapter plate | mechanical_adapter | stack end, nut side | - | public |
| end-adapter-fixed | GenCube End adapter plate | mechanical_adapter | stack end, fixed side | - | public |
| mid-tie | GenCube Mid-stack tie frame | mechanical_adapter | mid stack | - | public |

## Ordre d'empilement et plan des emplacements

### Empilement main

Ordre donné par la mission : eps, obc, mtq, radio. Ordre selon la règle : eps, obc, mtq, radio.

| Position | Désignateur | Pas | Hauteur d'après | Adaptateur | Hauteur (mm) | Depuis l'extrémité de référence (mm) |
|---|---|---|---|---|---|---|
| 1 | eps | 1 | un pas, supposé | pas d'adaptateur | 15,00 | 5,00 |
| 2 | obc | 1 | un pas, supposé | carte vierge d'ordinateur | 28,60 | 20,00 |
| 3 | mtq | 1 | un pas, supposé | pas d'adaptateur | 15,00 | 48,60 |
| 4 | radio | 1 | un pas, supposé | carte vierge de charge | 28,60 | 63,60 |

Longueur de l'empilement : 86,80 mm entre les faces intérieures des adaptateurs d'extrémité, dans la colonne 0. La vérification mécanique (gencube mech check-stack) donne la même longueur.

Longueur de rail 340,5 mm, longueur utilisable à l'intérieur 320,5 mm, longueur de la charge utile 120,0 mm.

| Colonne | Empilements (mm) | Charge utile (mm) | Marge (mm) | Convient |
|---|---|---|---|---|
| 0 | 86,80 | 120,0 | 113,70 | oui |

## Contrôle d'empilement des cartes nues

### Empilement main

Broches employées : accord: 8, utilisée par une seule carte: 39.

- [avertissement] eps : aucun brochage d'empilement n'est chargé ; ses broches n'ont pas été contrôlées.
- [avertissement] mtq : aucun brochage d'empilement n'est chargé ; ses broches n'ont pas été contrôlées.
- [note] obc a besoin d'un adaptateur (carte vierge d'ordinateur) : 17 broche(s) à laisser ouverte(s), dont 0 dangereuse(s).
- [note] radio a besoin d'un adaptateur (carte vierge de charge) : 18 broche(s) à laisser ouverte(s), dont 0 dangereuse(s).

Le contrôle ci-dessus porte sur les cartes telles que livrées, empilées sans adaptateur. Les réalisations d'adaptateur ci-dessous laissent ouverte chaque broche en conflit.

## Réalisations d'adaptateur

| Désignateur | Carte vierge | État | Broches reliées | Broches ouvertes | Broches à risque | Liaisons | À confirmer |
|---|---|---|---|---|---|---|---|
| eps | pas d'adaptateur | brochage nécessaire | - | - | - | - | - |
| obc | carte vierge d'ordinateur | réalisation proposée | 8 | 17 | - | - | - |
| mtq | pas d'adaptateur | brochage nécessaire | - | - | - | - | - |
| radio | carte vierge de charge | réalisation proposée | 12 | 18 | - | - | - |

### Adaptateur de obc (`acubesat.obc-adcs.v2-5.gc-a`)

Reliées (fonction et broche de l'épine dorsale, puis broche de la carte si elle diffère) : CAN_A_L H1-1, CAN_A_H H1-3, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32
Laissées ouvertes : H1-45, H1-46, H1-47, H1-48, H1-49, H1-50, H1-52, H2-1, H2-3, H2-17, H2-18, H2-19, H2-20, H2-47, H2-48, H2-49, H2-51
Sortie vers le harnais, classe de port P3, connecteur - : H2-1, H2-3
Broches ouvertes qui pourraient être sorties, par classe de port : P4: H2-17, H2-18, H2-19, H2-20

Contrôles avant la première mise sous tension :

1. Vérifier le brochage de la carte par rapport au document du fabricant avant de fabriquer l'adaptateur.
2. Essai de continuité : chaque broche bloquée ouverte, chaque broche reliée connectée, aucun court-circuit entre voisines.
3. Avant de monter la carte du catalogue : alimenter l'empilement avec l'adaptateur seul et mesurer le 5 V, le 3,3 V et le bus batterie sur les broches de l'adaptateur côté carte. Toute broche non reliée doit être ouverte.
4. Hors tension, mesurer la résistance entre SDA et le 3,3 V, puis entre SCL et le 3,3 V, sur l'empilement assemblé ; elle doit correspondre à un seul jeu de résistances de tirage.
5. Hors tension, mesurer environ 60 ohms entre CAN haut et CAN bas sur l'empilement assemblé (deux terminaisons de 120 ohms).
6. Mesurer la résistance et la capacité entre les trous de fixation de la carte et le 0 V avant de la monter sur des entretoises conductrices.
7. Vérifier chaque broche de sortie vers le harnais par rapport à la définition de la classe de port avant de brancher un équipement.

### Adaptateur de radio (`libre-space.satnogs-comms.v0-3.gc-a`)

Reliées (fonction et broche de l'épine dorsale, puis broche de la carte si elle diffère) : CAN_A_L H1-1, CAN_A_H H1-3, I2C_B_SCL H1-21, I2C_B_SDA H1-23, I2C_A_SDA H1-41, I2C_A_SCL H1-43, GND H2-29, GND H2-30, GND H2-31, GND H2-32, VBAT H2-45, VBAT H2-46
Laissées ouvertes : H1-2, H1-4, H1-5, H1-6, H1-7, H1-8, H1-9, H1-10, H1-11, H1-12, H1-13, H1-15, H1-22, H1-24, H1-33, H1-34, H2-11, H2-12
Broches ouvertes qui pourraient être sorties, par classe de port : P3: H1-2, H1-4; P4: H1-5, H1-6, H1-7, H1-8, H1-13, H1-15, H1-22, H1-24; P8: H1-9, H1-10, H1-11, H1-12

Contrôles avant la première mise sous tension :

1. Vérifier le brochage de la carte par rapport au document du fabricant avant de fabriquer l'adaptateur.
2. Essai de continuité : chaque broche bloquée ouverte, chaque broche reliée connectée, aucun court-circuit entre voisines.
3. Avant de monter la carte du catalogue : alimenter l'empilement avec l'adaptateur seul et mesurer le 5 V, le 3,3 V et le bus batterie sur les broches de l'adaptateur côté carte. Toute broche non reliée doit être ouverte.
4. Hors tension, mesurer la résistance entre SDA et le 3,3 V, puis entre SCL et le 3,3 V, sur l'empilement assemblé ; elle doit correspondre à un seul jeu de résistances de tirage.
5. Hors tension, mesurer environ 60 ohms entre CAN haut et CAN bas sur l'empilement assemblé (deux terminaisons de 120 ohms).
6. Mesurer la résistance et la capacité entre les trous de fixation de la carte et le 0 V avant de la monter sur des entretoises conductrices.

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
| obc | empilement | inconnu | 1 | inconnu |
| radio | empilement | inconnu | 2 | inconnu |

Terminaisons : 2 nécessaires ; montées sur - ; état inconnu ou au choix sur obc, radio ; emplacements proposés obc, radio.
- obc : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.
- radio : régler sur monté. Aucune option n'est enregistrée pour cela ; il s'agit d'un changement de liaison ou d'une reprise à convenir avec le fabricant.

## Plan de harnais

| Harnais | De | Vers | Classe | Port | Classe d'après | Données de brochage | Clé de harnais (pièce, variante, révision, port) |
|---|---|---|---|---|---|---|---|
| W-sun-port1 | obc | sun | P5 | Port de capteur analogique | valeur par défaut de la catégorie | à définir ou à téléverser | solarmems.nanossoc-d60/-/-/port1 |
| W-antenna-rf | obc | antenna | - | câble coaxial | câble coaxial | à définir ou à téléverser | isispace.ants-deployable-antenna-system/-/-/rf |
| W1 | obc | payload | P3 | Port de nœud CAN | liste de harnais de la mission | à définir ou à téléverser | mission/W1 |
| W2 | obc | payload | P8 | Liaison de données de charge utile à haut débit | liste de harnais de la mission | à définir ou à téléverser | mission/W2 |
| W-inhibits | switches | eps | - | Les lignes des interrupteurs à retirer avant le vol, de séparation et de coupure passent par le harnais vers le système d'alimentation. Aucun adaptateur ne porte de fonction d'inhibition (décision du responsable). | décision du responsable | à définir ou à téléverser | isispace.iceps2-ieps-compact-eps/-/-/inhibits |

## Masse

| Élément | Quantité | Masse unitaire (g) | Confiance |
|---|---|---|---|
| eps | 1 | inconnu | inconnu |
| obc | 1 | inconnu | inconnu |
| mtq | 1 | inconnu | inconnu |
| radio | 1 | inconnu | inconnu |
| sun | 2 | 6,2 | extrait |
| antenna | 1 | 89,0 | extrait |
| tray | 1 | inconnu | inconnu |
| end-adapter | 1 | 45,8 | calculé |
| end-adapter-fixed | 1 | 45,9 | calculé |
| mid-tie | 1 | 24,0 | calculé |
| Adaptateurs (2) | 2 | 25,0 | supposé |
| Charge utile | 1 | 900,0 | - |
| Provision pour harnais et visserie | - | 58,4 | supposé |
| **Total** | - | **1225,5** | borne inférieure |

| Par rapport à | Limite (kg) | Marge (kg) | Convient | Confiance |
|---|---|---|---|---|
| CubeSat Design Specification Rev 14.1 | 6,00 | 4,775 | inconnu (borne inférieure 1,225 kg) | confirmé |
| Exolaunch EXOpod Nova, emplacement 3U | 7,00 | 5,775 | inconnu (borne inférieure 1,225 kg) | confirmé |
| Exolaunch EXOpod Nova, emplacement 3U XL | inconnu | - | inconnu | inconnu |
| Voyager (Nanoracks) NRCSD, 3U, déploiement depuis l'ISS | 4,80 | 3,575 | inconnu (borne inférieure 1,225 kg) | confirmé |
| JAXA J-SSOD, 3U, déploiement depuis l'ISS | 3,99 | 2,765 | inconnu (borne inférieure 1,225 kg) | calculé |
| Distributeur CSD de Rocket Lab (Planetary Systems), 3U | inconnu | - | inconnu | inconnu |
| ISISPACE ISIPOD, 3U | 6,00 | 4,775 | inconnu (borne inférieure 1,225 kg) | de seconde main |

### Centre de gravité

Estimation depuis le centre géométrique, X, Y, Z en mm : 0,0, 0,0, 69,4.

Estimation du centre de gravité : chaque carte d'empilement est une masse ponctuelle au milieu de son emplacement, sur l'axe de la colonne de son empilement ; la position 1 se trouve à l'extrémité -Z de la longueur utilisable ; la charge utile se trouve à l'extrémité +Z ; un équipement hors des empilements sans position connue est placé au centre géométrique. C'est une première estimation, à remplacer par les propriétés de masse issues de la CAO.

| Par rapport à | Limite de part et d'autre (mm) | Convient |
|---|---|---|
| cds | 20,0, 20,0, 70,0 | oui |
| exolaunch-nova | 20,0, 20,0, 70,0 | oui |
| exolaunch-nova-xl | inconnu | inconnu |
| nanoracks-nrcsd | 20,0, 20,0, 60,0 | NON |
| jssod | inconnu | inconnu |
| csd | inconnu | inconnu |
| isispace | inconnu | inconnu |

## Puissance par mode

Puissance consommée par mode, d'après la table des modes de la mission et, là où elle ne dit rien, d'après la charge donnée par la fiche de chaque pièce. La production et le dimensionnement de la batterie relèvent de l'analyse de puissance.

| Mode | Fraction de temps | eps | obc | mtq | radio | sun | payload | Total (W) | Bus batterie (A / limite) |
|---|---|---|---|---|---|---|---|---|---|
| Survie | 0,05 | 0,30 | 0,50 | 0,20 | 0,30 | 0,20 | ? | 1,50 + | 0,25 / 4,0 |
| Nominal | 0,75 | 0,30 | 0,80 | 0,60 | 0,30 | 0,20 | ? | 2,20 + | 0,37 / 4,0 |
| Prise de vue | 0,10 | 0,30 | 0,90 | 0,60 | 0,30 | 0,20 | 2,50 | 4,80 | 0,80 / 4,0 |
| Vidage | 0,10 | 0,30 | 0,80 | 0,60 | 5,00 | 0,20 | ? | 6,90 + | 1,15 / 4,0 |

Moyenne orbitale : 2,90 W.

Le courant du bus batterie est vérifié par rapport à 2,0 A par broche d'empilement (supposé).

## Charge utile face au contrat 3u-gc-a

| Élément | Charge utile | Contrat | Convient |
|---|---|---|---|
| masse de la charge utile | 900 | 1500 | oui |
| enveloppe de la charge utile | [90, 96, 120] | [90, 96, 150] | oui |
| puissance sur le rail 5 V | 2.5 | 3.0 | oui |
| interfaces de données (classes de port) | ['P3', 'P8'] | ['P1', 'P2', 'P3', 'P7', 'P8'] | oui |
| classe thermique | T1 | T1 | oui |
| plus forte puissance de la charge utile dans un mode, face au total en moyenne orbitale du contrat | 2.5 | 6.0 | inconnu |

## Classes thermiques

Les capacités T0, T1 et T3 sont des valeurs supposées. Elles reposent sur une conductance de liaison d'empilement qui n'a pas été mesurée pour l'entretoise de la gamme ; les valeurs publiées vont de 0,05 à 1,04 W/K. Considérer un résultat favorable comme provisoire tant que la liaison n'a pas été mesurée sous vide.

La dissipation est la moyenne orbitale de chaque équipement.

### Empilement main

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| eps | inconnu | 0,30 | - | - |
| obc | inconnu | 0,80 | - | - |
| mtq | inconnu | 0,58 | - | - |
| radio | inconnu | 0,77 | - | - |

### Équipements hors des empilements

| Désignateur | Classe | Dissipation (W) | Capacité (W) | Convient |
|---|---|---|---|---|
| sun | inconnu | 0,20 | - | - |
| antenna | inconnu | inconnu | - | - |

## Classes de mise à la masse

Un seul point de référence de masse, sur le système d'alimentation, relié à la structure par une tresse. Toute autre carte ou tout autre équipement est isolé de la structure ou relié à elle par une résistance et un condensateur.

| Classe | Équipements |
|---|---|
| inconnue | eps, obc, mtq, radio, sun, antenna |

## Statut d'exportation

Les conceptions de référence évitent les pièces soumises à un permis d'exportation : propulsion, récepteurs GNSS soumis à permis et viseurs d'étoiles de 20 secondes d'arc ou mieux. De telles pièces peuvent figurer dans une mission ; elles sont signalées ici, et seules les valeurs publiées par le fabricant sont enregistrées pour elles.

Aucune pièce n'est signalée.

> Les renseignements de ce rapport en matière de réglementation, de licences et d'exportation ne sont pas garantis et doivent être vérifiés auprès de l'autorité concernée.

## Complétude

**La conception est INCOMPLÈTE : 78 élément(s) à définir ou à téléverser pour 10 pièce(s).**

- **isispace.iceps2-ieps-compact-eps** (eps)
  - brochages: définir ou téléverser : brochage du connecteur d'empilement ; document : ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001 ; publié sur le site du fabricant
  - limites électriques: définir ou téléverser : plages de tension et limites de courant ; document : ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001 ; publié sur le site du fabricant
  - mise à la masse: définir ou téléverser : schéma de masse et liaison des trous de fixation ; document : ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001 ; publié sur le site du fabricant
  - jeu de commandes: définir ou téléverser : liste des commandes et des télémesures ; document : ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001 ; publié sur le site du fabricant
  - plan mécanique: définir ou téléverser : plan coté avec hauteurs des composants ; document : ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001 ; publié sur le site du fabricant
  - limites thermiques: définir ou téléverser : plages de température et dissipation par mode ; document : ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001 ; publié sur le site du fabricant
  - inhibitions: définir ou téléverser : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation ; document : ICEPS Option Sheet ISIS-ICEPS2-OS-0001 + ICEPS2 Datasheet ISIS-ICEPS2-DSH-0001 ; publié sur le site du fabricant
  - définir ou téléverser : composant le plus haut au-dessus et au-dessous de la carte (mechanical.height_above_mm, height_below_mm)
  - définir ou téléverser : masse (mechanical.mass)
  - définir ou téléverser : classe d'interface thermique T0 à T4 (thermal.thermal_class)
  - définir ou téléverser : classe de mise à la masse (grounding.grounding_class)
- **acubesat.obc-adcs.v2-5** (obc)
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
- **gencube.mech.mid-stack-tie.gc-a** (mid-tie)
  - mise à la masse: définir ou téléverser : bonding_resistance ; document : document non identifié ; non documenté ; à mesurer sur l'équipement (Résistance de liaison de cette pièce à la structure, en quatre fils, sur le premier matériel (objectif 2,5 mohm par joint, 20 mohm jusqu'au point de référence de masse).)
  - plan mécanique: définir ou téléverser : internal_envelope ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Enveloppe intérieure par module et longueur d'empilement utilisable entre les cadres d'extrémité)
  - plan mécanique: définir ou téléverser : mid_height_features ; document : Structure interface control document of the chosen vendor ; à demander au fabricant (Trous ou appuis sur les cadres latéraux, nervures ou rails à mi-hauteur pouvant recevoir une attache intermédiaire, avec leurs hauteurs)
  - limites thermiques: définir ou téléverser : stack_joint_conductance ; document : document non identifié ; non documenté ; à mesurer sur l'équipement (Conductance de joint du chemin d'empilement sous vide pour l'entretoise, le traitement et le couple retenus (plage publiée de 0,05 à 1,04 W/K par carte).)

## Tous les constats

- [avertissement] (adaptateurs) eps : aucun brochage d'empilement n'est chargé ; aucune réalisation d'adaptateur ne peut donc être proposée. Téléverser le brochage.
- [avertissement] (adaptateurs) obc : aucune entrée d'alimentation n'atteint un rail de l'épine dorsale avec cette réalisation d'adaptateur. Ses broches d'alimentation restent ouvertes et la fiche n'indique pas quel rail les alimente : H1-47 (EPS_3V3_ADCS), H1-48 (EPS_3V3_SU), H1-49 (EPS_3V3_OBC), H1-50 (EPS_3V3_RW), H1-52 (EPS_5V_SU), H2-47 (EPS_5V_PANELS), H2-48 (EPS_5V_ADM), H2-49 (EPS_12V_SU), H2-51 (EPS_5V_ADM). La conception est incomplète tant que ce point n'est pas défini.
- [avertissement] (adaptateurs) mtq : aucun brochage d'empilement n'est chargé ; aucune réalisation d'adaptateur ne peut donc être proposée. Téléverser le brochage.
- [avertissement] (bus) I2C-A : l'adresse I2C de obc n'est pas enregistrée.
- [avertissement] (bus) I2C-A : l'adresse I2C de radio n'est pas enregistrée.
- [avertissement] (bus) I2C-A : 0 jeu(x) de résistances de tirage monté(s) de façon sûre (-), 1 nécessaire(s) ; état inconnu ou au choix sur obc, radio. Emplacement proposé : obc.
- [avertissement] (bus) I2C-B : l'adresse I2C de radio n'est pas enregistrée.
- [avertissement] (bus) I2C-B : 0 jeu(x) de résistances de tirage monté(s) de façon sûre (-), 1 nécessaire(s) ; état inconnu ou au choix sur radio. Emplacement proposé : radio.
- [avertissement] (bus) CAN-A : 0 terminaison(s) montée(s) de façon sûre (-), 2 nécessaires ; état inconnu ou au choix sur obc, radio. Emplacements proposés : obc, radio.
- [avertissement] (bilans) Le total de masse est une borne inférieure : 5 pièce(s) sans masse enregistrée (eps, obc, mtq, radio, tray).
- [avertissement] (bilans) L'estimation du centre de gravité (0.0, 0.0, 69.4 mm) sort de la limite de 20, 20, 60 mm de part et d'autre (nanoracks-nrcsd).
- [avertissement] (bilans) Masse par rapport à la limite de 6,00 kg : inconnu. 1,23 kg est une borne inférieure tant que des masses manquent ; les définir ou les téléverser.
- [avertissement] (bilans) La mission n'indique pas la puissance de la charge utile pour le ou les modes safe, nominal, downlink ; elle y est comptée comme inconnue, et les totaux sont des bornes inférieures. La définir dans le tableau des modes, 0 W compris.
- [avertissement] (bilans) Les totaux de puissance sont des bornes inférieures : aucune charge n'est connue pour payload.
- [avertissement] (thermique) Aucune classe thermique n'est enregistrée pour antenna, eps, mtq, obc, radio, sun ; ils sont exclus des sommes thermiques.
- [avertissement] (mise à la masse) Classe de mise à la masse inconnue pour eps, obc, mtq, radio, sun, antenna. Mesurer la résistance et la capacité entre trous et 0 V au contrôle de réception, puis enregistrer la classe.
- [avertissement] (complétude) La conception repose sur des données manquantes : 78 élément(s) à définir ou à téléverser pour 10 pièce(s).
- [note] (empilement) Bilan de hauteur : 206,8 mm employés sur 320,5 mm utilisables.
- [note] (bus) CAN-A : obc n'a pas d'identifiant de nœud enregistré ; identifiant proposé 1.
- [note] (bus) CAN-A : radio n'a pas d'identifiant de nœud enregistré ; identifiant proposé 2.
- [note] (bilans) Placés au centre géométrique pour l'estimation du centre de gravité, faute de position : sun, antenna, end-adapter, end-adapter-fixed, mid-tie.
- [note] (charge utile) Les valeurs du contrat 3u-gc-a sont provisoires et marquées comme supposées ; les analyses les remplaceront.
- [note] (exportation) Aucune pièce de la mission n'appartient à une catégorie citée par la décision sur l'exportation ni n'est marquée comme contrôlée.

---

Les renseignements de ce rapport en matière de réglementation, de licences et d'exportation ne sont pas garantis et doivent être vérifiés auprès de l'autorité concernée.
