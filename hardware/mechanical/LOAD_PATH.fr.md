# Chemins d'efforts de la cage d'empilement GenCube

**Statut : description de conception, non construite, non vérifiée, pas pour le vol.** Licence : CERN-OHL-P-2.0. English: [LOAD_PATH.md](LOAD_PATH.md)

Repère utilisé : origine au coin de la carte opposé au connecteur d'empilement, x le long du bord de 90,17 mm, y vers le bord du connecteur, z le long des tiges. Les tiges se trouvent en (5,08 ; 5,08), (85,09 ; 5,08), (8,89 ; 90,805) et (82,55 ; 90,805) mm.

## Les pièces

- **Cage d'empilement.** Quatre tiges M3 en acier inoxydable A4-80. Sur chaque tige, des entretoises en aluminium (6,0 mm extérieur, alésage de 3,2 mm) alternent avec les coins des cartes. Au pas proposé de 15 mm, une entretoise entre deux cartes mesure 13,4 mm. Le bas de chaque tige est vissé et freiné dans l'adaptateur d'extrémité taraudé ; le haut traverse l'autre adaptateur et reçoit un écrou muni d'un dispositif de freinage.
- **Adaptateurs d'extrémité.** Deux plaques, une à chaque bout de l'empilement. Chacune porte les quatre trous de cage et le motif de trous du cadre ou de la nervure d'extrémité de la structure.
- **Attache intermédiaire.** Un cadre de 2 mm placé entre deux cartes, serré sur les quatre tiges entre deux entretoises raccourcies. Des blocs sur ses deux côtés x, hors du contour des cartes, reçoivent des vis traversant la paroi de la structure ou le panneau de cisaillement GenCube.
- **Plateau d'équipement.** Une plaque sur les quatre tiges qui porte un équipement qui n'est pas une carte d'empilement. Un plateau attaché a les mêmes blocs de paroi que l'attache.
- **Équerre de panneau.** Une équerre en L entre la structure et un panneau, avec le motif du fabricant du panneau sur une aile.

## Effort le long des tiges (z)

1. Une carte et ses composants accélèrent selon z. La carte fléchit comme une plaque et transmet son effort d'inertie à ses quatre coins. Le connecteur d'empilement n'est pas compté comme chemin d'effort ; l'ISO 17981 demande qu'un équipement ne s'appuie pas sur les autres pour se tenir.
2. À chaque coin, la carte est serrée entre l'entretoise du dessous et celle du dessus. L'effort entre dans la colonne d'entretoises sous forme d'une variation de compression : davantage d'un côté de la carte, moins de l'autre.
3. La précharge des tiges garde chaque entretoise en compression. La précharge nécessaire est l'effort de la carte par coin multiplié par le coefficient de décollement ; le modèle en tire une masse maximale par station et une masse maximale d'empilement.
4. La colonne porte l'effort jusqu'aux adaptateurs d'extrémité. Un effort axial extérieur se partage entre tige et entretoises selon leurs raideurs : environ 41 % passe dans la tige en traction supplémentaire, le reste décharge les entretoises.
5. Chaque adaptateur d'extrémité travaille en flexion de plaque entre les quatre positions des tiges et les trous d'interface de la structure. Les cadres ou nervures d'extrémité transmettent l'effort aux cadres latéraux et aux rails.
6. Les rails s'appuient sur le déployeur : sur les faces d'extrémité des rails et la plaque de poussée selon z, sur les glissières du déployeur dans les directions transverses.

L'attache intermédiaire est mince et fléchit facilement selon z. Elle ne reprend aucun effort dans cette direction.

## Effort transverse aux tiges (x et y)

1. Une carte est raide dans son plan. Son effort d'inertie latéral passe aux quatre serrages de coin par frottement entre les pastilles de la carte et les faces des entretoises. Si un coin glissait, le trou viendrait en appui sur la tige après environ 0,1 mm ; le modèle maintient l'effort sous la capacité de frottement.
2. Les quatre colonnes d'entretoises se déforment ensemble et se partagent l'effort à parts égales. Chacune fléchit comme une poutre entre ses appuis. Un appui est un adaptateur d'extrémité, une attache intermédiaire ou un plateau attaché.
3. La colonne est une chaîne d'entretoises et de coins de cartes. Elle ne transmet la flexion que par ses joints serrés. Tant que l'effort de serrage reste dans le noyau central de la section d'entretoise (0,96 mm de l'axe), les joints restent fermés et la colonne se comporte comme une seule poutre. Un moment plus élevé ouvre un côté d'un joint. Le critère de référence garde tous les joints fermés.
4. Les cartes ne peuvent pas servir de barreaux entre les colonnes. Une carte est plusieurs dizaines de fois plus souple en flexion qu'une colonne d'entretoises ne l'est en rotation ; aucun effet de cadre n'est pris en compte. La tige seule a environ un douzième de la raideur en flexion de l'entretoise et n'est pas comptée.
5. À une attache, la réaction de la colonne passe des faces d'entretoise dans la plaque d'attache au niveau de la pastille de coin, parcourt une courte distance dans le plan de la plaque jusqu'au bloc de paroi, puis sort par la vis M3 dans la paroi de la structure. La paroi la transmet aux rails en cisaillement.
6. À un adaptateur d'extrémité, la réaction passe dans la plaque puis dans les vis d'interface en cisaillement.

Entre les attaches, la flexion des colonnes fixe à la fois le premier mode latéral de l'empilement et la marge des joints. `docs/hardware/mechanical/ENVELOPE_TABLE.fr.md` donne la masse maximale par portée.

## Ce que reprend chaque pièce

| Pièce | Reprend | Ne reprend pas |
|---|---|---|
| Tige | La précharge en traction ; une part de l'effort axial | La flexion (reprise par la colonne d'entretoises) |
| Entretoise | La précharge en compression ; l'effort axial ; la flexion de la colonne | La traction : un joint s'ouvre avant |
| Adaptateur d'extrémité | Tout l'effort axial ; la réaction latérale des portées d'extrémité | - |
| Attache intermédiaire | La réaction latérale des deux portées qu'elle sépare ; la chaleur des coins vers la paroi | L'effort axial |
| Plateau d'équipement | L'effort d'inertie de l'équipement vers les quatre tiges, en flexion de plaque ; pour un plateau attaché, aussi son effort latéral vers la paroi | L'effort axial vers la paroi |
| Équerre de panneau | L'effort d'inertie du panneau et l'extrémité côté panneau d'un chemin thermique | Les efforts de l'empilement |

## Chemin de liaison électrique

Les rails sont anodisés dur là où ils touchent le déployeur (CubeSat Design Specification 2.2.13) ; le satellite n'est donc pas relié électriquement au lanceur par eux. À l'intérieur, la liaison passe par des faces de contact à conversion chimique (MIL-DTL-5541 classe 3) : entretoise sur adaptateur d'extrémité et sur attache, bloc d'attache sur paroi, adaptateur d'extrémité sur cadre d'extrémité. Aucune rondelle anodisée ne doit se trouver dans cette chaîne. Objectifs de la note de recherche 11 : 2,5 mΩ par joint et 20 mΩ de tout point de la structure au point de référence de masse.

Les entretoises sont conductrices ; elles relient donc les trous de fixation de toutes les cartes entre eux et à la structure. Les cartes dont les trous sont reliés au 0 V par une résistance et un condensateur, ou pas reliés du tout, sont acceptées telles quelles. Une carte dont les trous sont reliés directement au 0 V demande des rondelles épaulées isolantes à ses quatre coins, sauf si elle porte le point de référence de masse. Ces rondelles changent la raideur du serrage et le frottement ; ce cas est hors de l'enveloppe actuelle.

La résistance de liaison de chaque joint est une mesure à faire sur le premier matériel.

## Chemin thermique

Classe T0 (chemin d'empilement) : la chaleur quitte une carte par ses quatre coins vers les entretoises, puis le long des colonnes jusqu'aux adaptateurs d'extrémité. Les conductances de joint publiées pour une carte sur quatre entretoises vont de 0,05 à 1,04 W/K, et les contacts dominent.

Classe T1 : l'attache intermédiaire sert aussi d'équerre T1 pour les cartes voisines. La chaleur va du coin de la carte dans l'entretoise courte (7,2 mm sous l'attache, 4,2 mm au-dessus), dans la plaque d'attache, sur environ 12 mm de plaque jusqu'au bloc de paroi, puis par le joint vissé dans la paroi. L'estimation est de 0,04 W/K avec le joint d'entretoise mesuré et de 0,22 W/K avec les joints vissés du manuel, soit 0,8 à 4,4 W pour une élévation de 20 K. La capacité de 4 W de la classe n'est atteinte qu'en haut de cette plage. La conductance du joint d'empilement pour l'entretoise, le traitement et le couple retenus doit être mesurée sous vide avant de compter l'attache comme chemin T1.

Une équerre de panneau offre au panneau une surface de contact de 2,6 cm² pour un chemin par tresse ou équerre vers une face rayonnante.
