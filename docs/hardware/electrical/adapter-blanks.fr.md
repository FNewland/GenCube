# Cartes vierges d'adaptation en empilement : exigences et conception

État : **non fabriquées, non vérifiées, pas pour le vol**. Trois conceptions sur papier : `gc-blank-load`, `gc-blank-power`, `gc-blank-computer`. Source de référence : `hardware/electrical/boards/`. Licence : CERN-OHL-P-2.0.

## But

Une carte vierge se place dans l'empilement sous une carte du catalogue. Son connecteur inférieur s'enfiche dans l'épine dorsale ; la carte s'enfiche dans son connecteur supérieur. La carte vierge laisse passer le noyau GC-A et laisse ouverte toute autre broche. Un fichier de montage (`gencube.adapter/1`) indique les positions de liaison à poser pour une carte ; le vérificateur contrôle ce fichier avant toute soudure. Un seul circuit imprimé par carte vierge, un fichier de montage par carte.

Une carte qui n'est pas au sommet de l'empilement et qui transmet ses propres broches vers le haut demande une seconde carte vierge au-dessus d'elle. C'est une question d'empilement, traitée par le configurateur.

## Exigences communes aux trois cartes vierges

| Id | Exigence | Réponse de la conception | Vérification |
|---|---|---|---|
| A-01 | Contour de 90,17 mm sur 95,89 mm et quatre trous de 3,2 mm tirés du profil ; zone interdite de 6,4 mm à chaque trou | `mechanical: {outline: profile, holes: profile}` ; trous isolés, non métallisés | `mechanical` |
| A-02 | L'embase du dessus et les broches du dessous ne partagent pas de trous | embase CMS sur la face supérieure, barrette CMS sur la face inférieure, même position XY ; ou sandwich à deux cartes (voir Construction) | dessin, fichier KiCad |
| A-03 | Chaque fonction du noyau est continue du connecteur inférieur au connecteur supérieur | les broches inférieures du noyau sont sur le réseau de la fonction ; trois broches de masse sont en cuivre continu ; toute autre broche du noyau atteint le connecteur supérieur par des liaisons posées à la livraison | `core_continuity` |
| A-04 | Toute broche hors noyau est ouverte à la livraison | les broches inférieures hors noyau n'ont qu'une pastille ; les broches supérieures hors noyau n'atteignent que des positions de liaison ouvertes | `non_core_open` |
| A-05 | Les broches d'empilement portent les charges indiquées aux 2,0 A par broche du profil | rails sur deux broches (4,0 A), masse sur quatre (8,0 A) ; charges indiquées de 3,0 A sur la batterie, 2,0 A sur le 5 V, 2,0 A sur le 3,3 V, 7,0 A de retour | `power_pin_current` |
| A-06 | Un champ de liaisons relie jusqu'à huit lignes de service | lignes `S1` à `S8` ; chacune peut être reliée à toute broche supérieure (`SM`), à un signal du noyau (`SS`) et à des broches de harnais (`HL`) | `service_lines` |
| A-07 | Un rail peut être amené sur toute broche supérieure | champ de puissance `PM` : quatre rails par 104 broches, deux positions en série pour chaque paire | `two_link_rule` |
| A-08 | Une liaison posée, ou laissée en place, par erreur ne relie jamais deux réseaux d'alimentation | tout trajet entre une broche câblable et un rail traverse deux positions propres à cette paire ; les liaisons de rail et de masse du noyau sont doublées elles aussi | `single_link_power_short`, `two_link_rule`, et la même énumération sur chaque montage |
| A-09 | Aucune fonction d'inhibition ; les broches d'inhibition ne traversent jamais | aucun réseau d'inhibition n'existe sur une carte vierge ; la vérification refuse un montage qui touche une broche que la fiche de pièce désigne comme borne d'interrupteur | `no_inhibit_routing`, constat `inhibit_routed` |
| A-10 | Connecteurs de harnais par classe de port | quatre connecteurs à verrouillage par carte vierge ; broches d'alimentation derrière leur propre liaison ouverte ; broches de signal au choix vers les lignes de service | liste d'interconnexions |
| A-11 | Ni terminaison ni résistance de tirage à la livraison | une terminaison CAN divisée derrière deux liaisons ouvertes ; aucune résistance de tirage sur la carte vierge | `bus_rules` |
| A-12 | Les positions de liaison tiennent sur la carte | rangées sur une grille simple dans la surface libre des deux faces | `link_area` (place pour le routage non évaluée) |

## Description de la conception

**Noyau.** Seize broches, dix fonctions. H2-29, H2-30 et H2-32 sont en cuivre d'une face à l'autre. Les six broches de signal passent chacune par un pont de soudure fermé que l'on peut couper. Les six broches de rail et H2-31 passent chacune par deux liaisons 0 ohm en série, prévues pour 2 A ou plus. Deux liaisons en série coûtent de la résistance dans le rail ; elles apportent ceci : un montage qui doit tenir une broche de batterie d'une autre classe de tension à l'écart de l'épine dorsale reste sûr si l'une des deux liaisons est laissée en place par erreur.

**Champ de puissance `PM`.** Pour chacun des rails 3,3 V, 5 V, batterie et 0 V, et chacune des 104 broches supérieures, deux positions ouvertes en série avec un nœud privé entre elles : 832 positions. Hypothèse de 1 A par trajet ; une carte qui en demande plus emploie deux broches.

**Champ de service `SM`, champ de source `SS`, champ de harnais `HL`.** Huit lignes. `SM` relie une ligne à toute broche supérieure (832 positions). `SS` relie une ligne à l'un des six signaux du noyau (48 positions). `HL` relie une ligne à une broche de signal de harnais. Un bus déplacé (par exemple un second bus I2C qu'un ordinateur place sur d'autres broches) prend une ligne par signal. Une paire UART vers un harnais prend deux lignes, et le croisement tient au choix de la ligne pour chaque broche.

**Broches d'alimentation de harnais.** Chaque broche d'alimentation d'un connecteur de harnais a une liaison ouverte vers son propre rail et aucun autre. Le schéma du noyau n'a pas encore de champ pour demander ces liaisons dans un fichier de montage ; elles sont posées sur une note du montage en attendant.

**Nombre de positions.** Carte de charge 1 855, ordinateur 1 883, alimentation 2 715. Sur une grille simple elles occupent environ 40 % de chaque face des cartes de charge et d'ordinateur. Sur la carte d'alimentation la face inférieure est pleine à environ 90 %, ce qui ne laisse pas de place aux pistes : voir Questions ouvertes.

## Construction

Deux façons d'éviter que l'embase et les broches partagent les mêmes trous. La liste d'interconnexions est la même pour les deux.

1. **Montage en surface sur les deux faces** (dessiné dans les fichiers générés). Pièces candidates : une embase CMS 2 x 26 dessus et une barrette CMS 2 x 26 dessous, deux de chaque. Aucun ancrage traversant : les tiges et les entretoises portent toute la charge, et les longueurs d'entretoise se règlent d'après les hauteurs de connecteur mesurées pour que les connecteurs flottent.
2. **Sandwich à deux cartes.** Une carte supérieure mince avec embases traversantes et champs de liaisons, une carte inférieure mince avec broches traversantes, réunies par une petite mezzanine qui ne porte que les dix réseaux du noyau. Plus haut et plus lourd, deux assemblages, aucune incertitude sur l'empreinte.

La question du pas tranche entre les deux. H1 et H2 sont deux barrettes à double rangée dont les axes sont distants de 5,08 mm : les pattes intérieures des deux barrettes se font face à 2,54 mm. La largeur des pattes du type CMS ne figure pas sur la page du catalogue. Si les pattes se touchent, la construction 1 est impossible avec des pièces standard.

## Bilan de hauteur

Lancer `python -m gencube.hw --lang fr height gc-blank-load`. Valeurs en millimètres.

| Élément | Valeur | État |
|---|---|---|
| Corps de l'embase de la carte du dessous | 11,05 | catalogue |
| Corps de la barrette sous la carte vierge | 2,5 | estimation ; absent de la page lue |
| Carte vierge | 1,6 | hypothèse |
| Corps de l'embase sur la carte vierge | 8,5 | estimation ; absent de la page lue |
| Écart imposé par les queues de 10,59 mm de la carte du dessus (insertion de 7,24 mm au plus) | 3,35 | calculé |
| Carte du dessus | 1,6 | hypothèse |
| De la face supérieure de la carte du dessous à celle de la carte du dessus | 28,6 | contient deux estimations |

Pour un pas de 15 mm la carte vierge coûte 13,6 mm, soit presque un emplacement de carte. Le picot de 5,84 mm de la barrette tient dans la plage d'insertion de 3,68 à 6,35 mm de l'embase du dessous.

## Carte vierge de charge `gc-blank-load`

Pour une radio, une unité d'attitude ou une carte d'interface de charge utile qui tire son alimentation de l'épine dorsale.

| Connecteur | Classe de port | Broches |
|---|---|---|
| J10 | P1, petit port I2C | 3,3 V, 5 V, 0 V, SDA, SCL, validation |
| J11 | P2, RS-485 ou RS-422 | 5 V, 0 V, A, B, Y, Z, remise à zéro, blindage |
| J12 | P3, nœud CAN | 3,3 V, 5 V, batterie, 0 V, CAN bas, CAN haut |
| J13 | P4, UART avec impulsion par seconde | 3,3 V, 0 V, TX, RX, PPS, remise à zéro |

J12 a deux liaisons ouvertes de plus qui prélèvent le CAN de l'épine dorsale pour un nœud monté sur harnais. Les lignes de service ne portent que des signaux, 0,5 A par hypothèse ; la vérification refuse une broche d'alimentation sur une ligne de service de cette carte.

## Carte vierge d'alimentation `gc-blank-power`

Pour un système d'alimentation ou une carte batterie, qui alimente les rails.

- Les broches de batterie passent par défaut et peuvent être tenues à l'écart de l'épine dorsale (quatre liaisons retirées) quand le bus de la carte est d'une autre classe. La vérification compare la plage de tension de la pièce à celle du profil.
- Les huit lignes de service peuvent porter des sorties d'alimentation commutées vers le harnais. Chaque position des champs de service et de harnais est doublée et dimensionnée pour 2 A (hypothèse).
- Aucune fonction d'inhibition. Les bornes d'interrupteur du système d'alimentation placées sur des broches d'empilement restent ouvertes sur la carte vierge ; les interrupteurs sont câblés par le harnais propre au système d'alimentation.

| Connecteur | Classe de port | Broches |
|---|---|---|
| J10, J11 | P9, sorties d'alimentation commutées | deux sorties, deux retours chacun |
| J12 | P3, nœud CAN | 3,3 V, 5 V, batterie, 0 V, CAN bas, CAN haut |
| J13 | P1, petit port I2C | 3,3 V, 5 V, 0 V, SDA, SCL, validation |

## Carte vierge d'ordinateur `gc-blank-computer`

Pour un ordinateur de bord.

| Connecteur | Classe de port | Broches |
|---|---|---|
| J10 | P4, UART avec impulsion par seconde | 3,3 V, 0 V, TX, RX, PPS, remise à zéro |
| J11 | P2, RS-485 ou RS-422 | 5 V, 0 V, A, B, Y, Z, remise à zéro, blindage |
| J12 | P1, petit port I2C | 3,3 V, 5 V, 0 V, SDA, SCL, validation |
| J13 | P3, nœud CAN | 3,3 V, 5 V, batterie, 0 V, CAN bas, CAN haut |
| J14 | aucune pour l'instant : port de mise au point | tension de référence, 0 V, six lignes affectées par le montage |

J13 reçoit un équipement CAN relié par harnais, par exemple une charge utile en CAN (décision du responsable du 15 décembre 2026). Comme sur la carte vierge pour carte de charge, il a deux liaisons ouvertes supplémentaires qui prélèvent le CAN de l'épine dorsale.

J14 sert le port de mise au point externe que demande le profil GC-B. Aucune classe de port ne le couvre : un montage nomme donc le connecteur directement et le vérificateur signale que la classe diffère.

## Ce que les cartes vierges ne font pas

- Pas de conversion de niveaux, pas de tampon I2C, pas d'isolement de bus. Une carte à d'autres niveaux logiques ou à bus bloqué demande un adaptateur actif, qui est une autre conception.
- Pas de régulation. Une carte d'une autre classe de batterie est tenue à l'écart du bus ; elle n'est pas convertie.
- Une broche de masse en cuivre continu (H2-29, H2-30, H2-32) ne peut pas être isolée. Une carte qui emploie une de ces positions à autre chose ne peut pas utiliser une carte vierge.
- Un rail sur une ligne de signal par une seule liaison fautive reste possible sur les cartes de charge et d'ordinateur (le champ de service est simple). La vérification compte ces cas ; l'essai de continuité avant la première mise sous tension en est la protection.

## Questions ouvertes

- Largeur des pattes et hauteurs de corps des deux familles de connecteurs CMS : demander les plans au fabricant ou mesurer des échantillons. Cela fixe la construction et la hauteur d'empilement.
- Géométrie des ponts de soudure et largeur de piste pour 0,5 A, 1 A et 2 A sous vide ; résistance de contact de deux liaisons de plus par broche de rail.
- Possibilité de router environ 1 900 positions sur six couches, et environ 2 700 sur la carte d'alimentation. Une carte d'alimentation réduite (moins de broches accessibles au champ de service doublé) est la solution de repli.
- Méthode d'inspection d'environ 1 900 positions ouvertes après assemblage.
- Données de dégazage des corps de connecteur et du stratifié.
- Vibrations : une carte vierge est une carte légère sur les trous standard ; les joints CMS ne doivent pas porter de charge.
