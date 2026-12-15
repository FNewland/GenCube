# Ingénierie GenCube : l'enveloppe et les générateurs

Cette partie de GenCube contient l'enveloppe pré-analysée (`gencube.analysis`) et les générateurs de documents (`gencube.generate`). English: [README.md](README.md).

**L'enveloppe est une analyse. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.** Une table qui indique « conforme » dit qu'une conception se situe dans ce qui a été analysé, sous les hypothèses listées avec la table. Elle ne remplace ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement. Les règles, licences et questions d'exportation citées dans les sorties ne sont pas garanties et doivent être vérifiées auprès de l'autorité concernée.

## Commandes

```
python -m gencube.analysis run                      # lance toutes les grilles, écrit data/envelope/*.yaml (environ 5 s)
python -m gencube.analysis list                     # axes et tables de chaque enveloppe
python -m gencube.analysis --lang fr check MISSION -e INGENIERIE [--design RAPPORT] [--yaml]
python -m gencube.generate MISSION -e INGENIERIE [--design RAPPORT] -o SORTIE [--languages en|fr|both] [--doc mass_budget]
```

`MISSION` est un fichier `gencube.mission/1`, ou un rapport de conception du configurateur (`gencube.design/1`), qui contient la mission dont il est issu. `--design RAPPORT` fournit le rapport de conception avec un fichier de mission. `INGENIERIE` est un fichier `gencube.engineering/1` facultatif (voir ci-dessous). Les identifiants, les clés et les options restent en anglais.

## Données d'entrée

Les générateurs travaillent à partir d'une *conception résolue* (`gencube.analysis.design.ResolvedDesign`) : des éléments avec leur masse, leur puissance par mode, leur classe thermique et leur position, ainsi que l'orbite, le choix de lancement et quelques réglages. `resolve()` la construit à partir du fichier de mission et du catalogue. Les fiches publiques des équipements commerciaux ne contiennent que des données générales : la plupart des masses, puissances et classes thermiques y sont donc inconnues. Le fichier d'ingénierie les fournit comme valeurs de travail, avec leur niveau de confiance :

| Clé | Signification |
|---|---|
| `parts.<repère>` | `mass`, `power_w` par mode, `power_default_w`, `thermal_class`, `operating_c`, `u_faces` |
| `extras` | Éléments hors de la liste de la mission : structure, panneaux, antennes, harnais |
| `panel_layout`, `attitude` | `body` ou `deployable` ; `tumbling`, `nadir` ou `sun_pointing` |
| `battery.capacity_wh`, `eclipse_mode` | Capacité de la batterie ; mode supposé en éclipse |
| `radios`, `ground`, `data` | Valeurs radio différentes de la radio de référence ; classe de station, latitude et élévation minimale ; volumes de données |
| `shielding_mm_al`, `drag.cd`, `stack.load_g`, `launch` | Blindage, coefficient de traînée, charge quasi statique, fournisseur et date quand la mission les laisse vides |

Une valeur que personne n'a fournie reste inconnue. Une masse inconnue laisse le bilan de masse incomplet ; elle n'est jamais remplacée par une estimation. Une conception résolue peut être enregistrée et relue (`to_dict`, `from_dict`, schéma `gencube.resolved_design/1`). Le rapport de conception du configurateur (`gencube.design/1`) est accepté en entrée : il apporte l'ordre d'empilement, les adaptateurs et leur masse, ainsi que toute masse, puissance par mode ou classe thermique que la mission, le catalogue et le fichier d'ingénierie laissent inconnue. Il ne remplace jamais une valeur connue, et une valeur qu'il donne comme inconnue reste inconnue. Il apporte aussi les harnais que le configurateur a prévus et que le fichier de mission ne liste pas (équipements hors empilement, câble coaxial d'une antenne, lignes d'inhibition), de sorte que la liste des harnais et le rapport de conception nomment les mêmes harnais.

## Niveau de confiance

Chaque nombre porte l'un des niveaux de confiance du noyau. Les valeurs tirées des notes de recherche gardent le statut que la note leur a donné : une valeur lue dans un document d'origine par extraction de texte est `extracted` tant que personne ne l'a vérifiée dans le PDF ; un calcul sur de telles valeurs est `derived` ; tout le reste est `assumed`, avec la justification dans le fichier de données.

## Les tables d'enveloppe

Chaque fichier de `data/envelope/` donne ses axes, ses tables, ses hypothèses avec leur niveau de confiance, un court énoncé du modèle et la vérification indépendante appliquée par ses tests. Les données d'entrée sont dans `data/envelope/inputs/` ; après une modification, relancer les grilles. Une consultation interpole linéairement entre les points de grille sur les axes numériques, exige une correspondance exacte sur les axes de catégories et n'extrapole jamais : hors de la grille, elle répond par l'axe en cause et l'analyse nécessaire.

| Table | Ce qu'elle signifie | Hypothèses principales |
|---|---|---|
| `orbit` | Période, inclinaison héliosynchrone, plage de l'angle bêta, éclipse la plus courte et la plus longue pour des orbites circulaires de 400 à 650 km : héliosynchrones à cinq heures locales du nœud ascendant, et inclinaison de l'ISS | Orbite circulaire, dérive du nœud due à J2, ombre cylindrique. Les nœuds d'après-midi sont ramenés à ceux du matin ; une mission est rattachée à une heure locale tabulée à 45 minutes près |
| `power` | Production moyenne sur l'orbite le jour le moins favorable et en moyenne annuelle, par taille, configuration de panneaux et attitude ; énergie tirée pendant la plus longue éclipse ; profondeur de décharge selon la charge et la capacité | 1,23 W par cellule (extrait), deux cellules par unité de face (supposé), facteurs de perte 0,90 x 0,90 x 0,95 (supposés), ni albédo ni ombrage. Bus batterie 2S de 6,0 à 8,4 V pour GC-A ; la classe de GC-B n'est pas arrêtée, son courant de bus n'est donc pas vérifié. Dans une consultation, les charges portent la provision de la politique de marges, et la charge en éclipse ajoute la puissance du réchauffeur de batterie issue de la consultation thermique ; une charge ou une puissance de réchauffeur manquante rend le résultat en éclipse inconnu |
| `thermal` | Température du puits de structure, chaude et froide, par taille, orbite et dissipation, à partir d'un modèle à un nœud ; conductance et capacité en puissance des classes thermiques T0 à T2 | Corps isotherme en rotation libre ; environnements chaud et froid du guide de l'AFRL (extraits) ; deux jeux de propriétés de surface ; 15 K d'incertitude de modèle et 5 K de marge de conception (extraits). Les valeurs des classes sont celles de la note de recherche 11, marquées supposées. Conductance d'un chemin d'angle de 0,0125 à 0,05 W/K par défaut, 0,26 W/K pour le cas optimiste |
| `link` | Rapport porteuse sur densité de bruit et marge en fonction de l'élévation pour l'UHF descendant, l'UHF montant et la bande S descendante, avec deux classes de station sol chacune | Les classes de station et les pertes de trajet sont supposées et déclarées dans les données d'entrée ; les valeurs de la radio de référence sont extraites quand la recherche les donne. Les valeurs radio propres à une mission sont appliquées comme des écarts en dB |
| `lifetime` | Temps de décroissance selon l'altitude, le coefficient balistique et le cas d'activité solaire ; densité du modèle | Atmosphère à diffusion statique dont les constantes sont citées de mémoire (supposées), recoupées avec une table de manuel ; activité constante pendant la décroissance ; surface de traînée égale au quart de la surface du corps |
| `radiation` | Dose totale annuelle selon la famille d'orbite, l'altitude et l'épaisseur d'aluminium | Estimation d'ingénierie sans calcul de transport, incertaine d'un facteur trois environ. Elle ne peut valider une conception qu'à son extrémité pessimiste |
| `structure` | Marges des tiges en flexion et en traction, premier mode de l'empilement, premier mode d'une carte, réponse et marge de flèche d'une carte | Quatre tiges M3 en appui simple sur les adaptateurs d'extrémité ; deux modèles de raideur (tiges seules, tiges avec entretoises serrées) ; carte assimilée à une plaque sur quatre appuis d'angle, borne inférieure de la fréquence ; enveloppe de qualification proposée dans la note de recherche 03 comme chargement. Pas entre cartes lu dans le profil (15,0 mm) ; premier mode visé pour l'empilement lu dans `data/mech/loads.yaml` (150 Hz). Les cartes vierges d'adaptation de l'empilement ne figurent pas dans ce modèle |

### Lire un résultat

| Résultat | Signification |
|---|---|
| conforme | Dans la grille, et la marge respecte la politique une fois l'incertitude déclarée appliquée |
| marginal | Marge positive mais inférieure à la politique, ou négative du seul fait de l'incertitude du modèle |
| non conforme | Hors limite même à l'extrémité favorable du modèle |
| inconnu | Une donnée manque (une masse, une puissance, une classe thermique, un rapport cyclique) |
| analyse requise | Hors de la grille, ou cas que l'enveloppe ne peut pas trancher (classe thermique T4, flèche de carte issue d'un modèle en borne inférieure, liaison en bande X) |

À garder à l'esprit :

- Le puits thermique est un nœud unique. Une attitude fixe a des faces chaudes et froides qu'il ne montre pas ; la consultation demande une analyse multi-nœuds pour les attitudes en pointage nadir et solaire.
- La température froide d'un équipement est prise au puits, sans compter sa chaleur propre.
- La vérification des cartes utilise une borne inférieure de la fréquence et l'enveloppe de qualification complète ; elle demande donc souvent un appui central ou un essai. C'est son rôle.
- La vérification du retrait de service applique la décision SMSE-009-26 d'ISDE telle que consignée dans la note de recherche 02 : désorbitation dans les cinq ans suivant la fin de vie, probabilité de réussite de 90 %, propulsion active au-dessus d'un apogée de 600 km, plus petite dimension de 10 cm. **Le texte de la règle doit être vérifié dans la décision elle-même** ; la note signale un point de formulation ouvert. « Conforme » exige que le temps de décroissance du cas d'activité faible tienne dans les cinq ans ; « marginal » signifie que seul le cas moyen y tient.

## Les documents produits

Chaque document est écrit sous la forme `<nom>.en.md`, `<nom>.fr.md` et `<nom>.yaml` (schéma `gencube.generated/1`).

| Document | Contenu |
|---|---|
| `envelope_check` | La conception consultée dans chaque enveloppe : marges, position par rapport à la grille, analyses restant à faire |
| `mass_budget` | Éléments avec niveau de confiance et provision ; marge par rapport à la limite de masse du fournisseur, ou au maximum type de la CDS si aucun fournisseur n'est choisi |
| `power_budget` | Puissance par élément et par mode, moyenne sur l'orbite pondérée par les rapports cycliques, production tirée de l'enveloppe, marge |
| `energy_budget` | Énergie par orbite, énergie d'éclipse, profondeur de décharge, puissance de réchauffeur tirée de l'enveloppe thermique |
| `link_budget` | Postes de chaque liaison à l'élévation minimale ; marge en fonction de l'élévation |
| `data_budget` | Données produites par jour comparées à la capacité de la liaison descendante vers une station, avec une durée de contact issue d'une simulation de trace au sol |
| `electrical_icd` | Broches et rails de l'épine dorsale lus dans le profil, ports de chaque équipement, données de fabricant restant à téléverser |
| `harness_list` | Harnais regroupés par classe de port, avec les signaux de la classe |
| `test_campaign` | Essais de qualification de la plateforme et essais de recette des unités de vol, avec niveaux, durées, sources et niveau de confiance |
| `launch_package` | Livrables avec leurs échéances par rapport au lancement, classés génériques, hybrides ou propres à la mission |
| `mass_properties_sheet`, `materials_list`, `battery_inhibit_description`, `hazard_summary` | Projets des livrables génériques, remplis à partir de la conception ; les champs absents de la conception sont marqués à compléter |

### Politique de marges

`data/envelope/inputs/margin_policy.yaml` : provision de 5 % sur les valeurs confirmées, de 10 % sur les valeurs extraites, de seconde main et calculées, de 20 % sur les valeurs supposées et inconnues ; marge système de 20 % sur la masse et la puissance ; profondeur de décharge d'au plus 30 % ; marge de liaison de 3 dB ; marge de données de 50 %. Ces chiffres sont des hypothèses de travail à confirmer par le responsable.

### Campagne d'essais et voie de flotte

La référence est la voie de qualification de flotte : une unité de qualification, essayée une fois pour la plateforme et jamais lancée, et des essais de recette sur chaque unité de vol. Chaque essai de la campagne indique de laquelle des deux il relève. Les niveaux de qualification sont l'enveloppe proposée dans la note de recherche 03 (`data/providers/platform-envelope.yaml`, calculée). Les niveaux des unités de vol sont ceux du fournisseur choisi (`data/providers/<fournisseur>.yaml`, avec source et niveau de confiance). Sans fournisseur, ou avec un fournisseur dont le guide ne donne que des graphiques, la campagne indique le spectre minimal de contrôle de fabrication comme valeur par défaut déclarée. Aucun niveau n'est fixé dans le code.

Les tests calculent le niveau global de chaque spectre à partir de ses points de cassure et le comparent au niveau indiqué par sa source. Deux spectres consignés échouent à cette comparaison (Arianespace SSMS, Nanoracks en arrimage souple) et sont signalés dans leur fichier ; la campagne répète l'avertissement quand l'un d'eux est utilisé.

## Exemples

`examples/engineering/1u`, `3u` et `6u` contiennent chacun un fichier de mission, un fichier d'ingénierie et les documents produits dans `out/`. Ce sont des exemples de lecture des tables et non des conceptions de vol : le 6U laisse ouverts son fournisseur et une classe thermique, et porte une liaison en bande X que l'enveloppe ne couvre pas, pour montrer comment apparaissent les éléments inconnus et les analyses manquantes.

La chaîne à partir du configurateur fonctionne sur les trois configurations de référence. `examples/configurator/engineering/` contient un fichier d'ingénierie par référence, avec les quelques réglages qu'un fichier de mission ne porte pas ; les masses, les classes thermiques et la capacité de batterie n'y figurent pas, et les sorties les donnent donc comme inconnues :

```
gencube configurator design examples/configurator/ref-3u-gc-a.yaml -o SORTIE
gencube analysis check SORTIE/ref-3u-gc-a.design.yaml -e examples/configurator/engineering/ref-3u-gc-a.engineering.yaml
gencube generate SORTIE/ref-3u-gc-a.design.yaml -e examples/configurator/engineering/ref-3u-gc-a.engineering.yaml -o SORTIE/documents
```

## Limites de cette version

- Le déploiement depuis l'ISS est une variante ultérieure : les données de Nanoracks et du J-SSOD sont présentes, mais les phases de sécurité, les règles de batterie et les limites de masse de l'ISS ne sont pas produites.
- Le centre de gravité et les moments d'inertie ne sont pas calculés ; ils nécessitent l'implantation mécanique.
- Aucune campagne protovol n'est produite.
- Les effets d'événements singuliers, la charge électrostatique et la CEM sont hors de l'enveloppe.
