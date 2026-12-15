# Configurateur GenCube : guide d'utilisation

English version: [README.md](README.md).

## Ce qu'il fait

Le configurateur lit un fichier de mission (`gencube.mission/1`) et le catalogue, puis écrit un rapport de conception. Il procède en neuf étapes :

1. Il résout chaque pièce choisie avec ses options, et note quelles données viennent du catalogue public et lesquelles viennent de votre magasin privé.
2. Il propose un ordre d'empilement et un plan des emplacements, et vérifie la hauteur de l'empilement par rapport au format.
3. Il lance le contrôle d'empilement du noyau sur les cartes nues et propose une réalisation d'adaptateur par carte, sur l'une des trois cartes vierges (carte de charge, système d'alimentation, ordinateur).
4. Il attribue les adresses I2C et les identifiants de nœud CAN, compte les jeux de résistances de tirage et les terminaisons par rapport aux règles du profil, et propose les réglages de fiche d'options qui lèvent les conflits.
5. Il planifie un harnais pour chaque équipement hors de l'empilement, par classe de port.
6. Il totalise la masse, une première estimation du centre de gravité et la puissance par mode, et les compare aux tables de format et de distributeur ainsi qu'au contrat de charge utile.
7. Il somme la dissipation par classe thermique et vérifie le mélange des classes de mise à la masse.
8. Il signale les pièces citées par la décision sur l'exportation.
9. Il indique si la conception est complète et, si elle est incomplète, énumère par pièce ce qu'il faut définir ou téléverser.

Une valeur que le configurateur ne possède pas est affichée comme inconnue et ajoutée à la liste de l'étape 9. Il ne comble jamais un manque par une supposition ; lorsqu'il doit supposer quelque chose pour avancer, l'hypothèse est un paramètre nommé, imprimé dans le rapport.

## Le lancer

```
python -m gencube.configurator design examples/configurator/ref-3u-gc-a.yaml -o out/
```

Cette commande écrit trois fichiers dans `out/` :

| Fichier | Contenu |
|---|---|
| `<identifiant de mission>.design.yaml` | Le rapport lisible par machine, schéma `gencube.design/1` (`schemas/gencube.design.1.schema.json`). Chaque texte y figure en anglais et en français. |
| `<identifiant de mission>.design.en.md` | Le rapport destiné aux personnes, en anglais. |
| `<identifiant de mission>.design.fr.md` | Le même rapport en français. |

Ajoutez `--adapters` pour écrire chaque réalisation d'adaptateur proposée dans un fichier `gencube.adapter/1` sous `out/adapters/`. La commande renvoie 0 si elle n'a trouvé aucune erreur, 1 si la conception comporte au moins une erreur, et 2 si un fichier n'a pas pu être lu.

Les options générales se placent avant la commande : `--lang fr` pour des messages en français, `--private DIR` pour le magasin privé, `--public-only` pour l'ignorer, `--root DIR` pour une autre racine de données.

Un rapport produit avec le magasin privé contient des données de brochage de fabricants. Ses premières lignes le signalent. Gardez un tel rapport hors du dépôt public. Les rapports de `examples/configurator/reports/` ont été produits avec `--public-only`.

## Paramètres et hypothèses

| Option | Valeur par défaut | Signification |
|---|---|---|
| `--pitch` | la valeur du profil, 15,0 mm (décision du responsable du 15 décembre 2026) | Pas entre cartes de la cage d'empilement, pour essayer une autre valeur. |
| `--adapter-height` | la valeur de la carte vierge d'adaptateur, 13,6 mm (`gencube hw height`) | Hauteur qu'un adaptateur ajoute sous sa carte dans l'empilement, pour essayer une autre valeur. |
| `--end-allowance` | 20 mm (supposée) | Longueur de rail non utilisable à l'intérieur de la structure, les deux bouts ensemble. |
| `--adapter-mass` | 25 g (supposée) | Masse d'un adaptateur réalisé. |
| `--harness-fraction` | 0,05 (supposée) | Harnais et visserie en fraction de la masse listée. |
| `--battery-class` | aucune | Pour GC-B, dont la classe de batterie n'est pas fixée : essayer `2S` (6,0 à 8,4 V) ou `4S` (12,0 à 16,8 V). |
| `--dispenser` | tous | Vérifier la masse et le centre de gravité par rapport à un seul distributeur de la table de format. |
| `--reorder` | non | Employer l'ordre d'empilement selon la règle même si la mission donne des positions. |

Le profil contient trois autres valeurs supposées dont les contrôles se servent : 2,0 A par broche d'empilement, et une tolérance de 5 % de part et d'autre sur les rails 5 V et 3,3 V.

## Ordre d'empilement, emplacements et hauteur

Lorsque chaque pièce d'un empilement porte une `position`, cet ordre est employé et l'ordre selon la règle est affiché à côté. La règle place la batterie et le système d'alimentation à l'extrémité de référence, puis l'ordinateur, les équipements d'attitude et les cartes de charge utile, et les radios à l'autre extrémité.

Une carte occupe un pas, ou davantage si sa fiche donne des hauteurs de composants qui l'exigent. Une carte sans hauteurs enregistrées est comptée pour un pas, et ses hauteurs passent dans la liste des éléments à définir. Une carte qui demande un adaptateur est plus haute d'autant. La longueur de l'empilement est la distance entre les faces intérieures des deux adaptateurs d'extrémité, calculée par la même fonction que `gencube mech check-stack` : les deux donnent donc une seule valeur pour un empilement. Une réalisation d'adaptateur qui laisse ouvertes toutes les entrées d'alimentation de sa carte est signalée : comme une erreur quand le brochage nomme des entrées 5 V, 3,3 V ou batterie, et comme un élément à définir quand les broches d'alimentation n'ont pas de rail identifié. La somme des empilements et de la longueur de la charge utile est comparée à la longueur de rail diminuée de la marge d'extrémité.

Avec GC-B, chaque nom d'empilement de la mission est un empilement court. Les empilements sont placés en colonnes en travers des rails (deux pour un 6U, quatre pour un 12U), et le rapport ajoute un plan de la liaison entre empilements : l'alimentation en étoile depuis l'empilement qui porte le système d'alimentation, les bus de données en chaîne, le port de mise au point vers le port d'accès. Le profil n'a pas fixé le connecteur ni les broches de cette liaison ; le plan n'est donc pas une réalisation.

## Réalisations d'adaptateur

Le contrôle d'empilement porte sur les cartes telles que livrées ; ses erreurs décrivent donc ce qui se passerait dans un empilement nu. Pour chaque carte dotée d'un brochage, le rapport donne ensuite une réalisation d'adaptateur :

- les broches du noyau reliées tout droit ;
- des liaisons pour une fonction du noyau que la carte porte sur une autre broche (par exemple le 3,3 V sur H1-45 relié à H2-27) ;
- toutes les autres broches que la carte emploie, laissées ouvertes, les broches à risque étant nommées ;
- des sorties vers le harnais, par classe de port, pour les broches que la liste de harnais de la mission demande ;
- les contrôles à faire avant la première mise sous tension.

Trois cas sont traités à dessein. Une broche dont la source nomme le bus CAN sans préciser la ligne est signalée comme « à confirmer » et inscrite pour vérification dans le document du fabricant. I2C-B garde H1-21 et H1-23 : une carte qui emploie ces broches pour autre chose se monte sur un adaptateur qui les laisse ouvertes. Une carte qui répète un même bus sur les deux paires de broches n'est reliée que sur la paire de son propre bus, afin que les deux bus de l'épine dorsale restent séparés.

Un adaptateur ne porte aucune fonction d'inhibition. Les bornes d'interrupteur placées sur des broches d'empilement restent ouvertes, et le rapport prévoit un harnais d'inhibition vers le système d'alimentation.

`python -m gencube.configurator families` trouve les cartes qui peuvent partager un même fichier de réalisation ; voir [ADAPTER_FAMILIES.md](ADAPTER_FAMILIES.md).

## Bus

Les membres de chaque bus sont les cartes d'empilement dont les broches reliées l'atteignent et les équipements hors de l'empilement qui s'y raccordent par harnais. Pour I2C, le rapport énumère les adresses enregistrées, les conflits et les adresses réservées. Pour CAN, il propose un identifiant de nœud là où aucun n'est enregistré. Lorsque la fiche d'options d'une pièce offre un choix qui déplace une adresse ou retire un jeu de résistances de tirage, le rapport propose ce choix. Lorsqu'aucune option n'est enregistrée, il indique que le changement est une modification de liaison ou une reprise à convenir avec le fabricant.

Le profil demande un jeu de résistances de tirage par bus I2C et deux terminaisons par bus CAN. Le rapport propose leur emplacement : les résistances de tirage sur l'ordinateur, les terminaisons aux deux extrémités du bus.

## Plan de harnais

Chaque équipement hors de l'empilement reçoit une entrée de harnais par port, avec sa classe de port (P1 à P10). La classe vient de la fiche de la pièce ; à défaut, du type de bus de l'équipement ; à défaut, d'une valeur par défaut de la catégorie, et dans ces deux derniers cas le port passe dans la liste des éléments à définir. Chaque entrée porte une clé formée de la pièce, de la variante, de la révision et du port, afin qu'une même conception de harnais serve toutes les missions qui emploient le même équipement.

## Bilans, classes thermiques et mise à la masse

La masse est la somme des masses enregistrées des pièces, des adaptateurs, de la charge utile et de la provision pour harnais. Une pièce sans masse enregistrée fait du total une borne inférieure, et la réponse face à chaque limite est alors « inconnu (borne inférieure X kg) », jamais « oui » ; une borne inférieure qui dépasse déjà une limite est signalée comme un dépassement. Le total est comparé à la limite de la spécification CubeSat et à celle de chaque distributeur.

L'estimation du centre de gravité place chaque carte d'empilement au milieu de son emplacement, la charge utile à l'extrémité +Z, et tout élément sans position au centre géométrique. C'est une première estimation, signalée par un avertissement lorsqu'elle sort d'une limite.

La puissance par mode vient de la table des modes de la mission ; là où la table ne dit rien pour une pièce, la charge de la fiche est employée. Une puissance de mode vaut pour une unité et est multipliée par la quantité de la pièce, comme dans `gencube.generate`. Une puissance de charge utile que la table n'indique pas pour un mode est inconnue, et non nulle, et fait des totaux des bornes inférieures. Le courant du bus batterie à sa tension la plus basse est comparé à la valeur admise par broche. La production et le dimensionnement de la batterie relèvent de l'analyse de puissance.

Les capacités thermiques par classe sont des valeurs supposées : 1 W pour T0, 4 W pour T1, 4 W par face de 1U pour T2, et la valeur de T0 pour une batterie (T3). Les valeurs de T0 et de T1 reposent sur une conductance de liaison qui n'a pas été mesurée pour l'entretoise de la gamme, et le rapport le rappelle à chaque fois. T4 demande toujours une analyse complète.

Pour la mise à la masse, le rapport énumère les pièces par classe et signale plus d'une carte reliée directement, une carte reliée directement qui n'est pas le système d'alimentation, et les classes inconnues.

## Signalement à l'exportation

Les pièces des catégories citées par la décision sur l'exportation (propulsion, récepteurs GNSS, viseurs d'étoiles) et celles dont la fiche indique qu'un permis est exigé sont signalées. Une conception qui comporte une pièce signalée est marquée comme ne convenant pas à une conception de référence. Ces renseignements ne sont pas garantis et doivent être vérifiés auprès de l'autorité concernée ; le rapport porte cet avis dans les deux langues.

## Complétude et liste de téléversement

La dernière section indique `complete` ou `incomplete`. Pour une conception incomplète, elle énumère par pièce chaque groupe de données partiel ou manquant avec le document du fabricant qui le contient, et chaque valeur que le configurateur a cherchée sans la trouver (masse, hauteurs, adresse I2C, classe thermique, etc.). Chaque ligne commence par « définir ou téléverser ».

Pour ajouter des données à une pièce du commerce, employez les commandes du noyau : `gencube data template PART` écrit un fichier à remplir, `gencube data import FILE` l'enregistre dans le magasin privé. Relancez ensuite le configurateur.

## Tables de format

`data/form_factors/<taille>.yaml` contient, pour chaque taille, les limites de la spécification CubeSat Rev 14.1 (masse, longueur de rail, limites du centre de gravité, dépassement, 45 minutes de silence radio, 30 minutes avant les déploiements, interrupteurs et inhibitions) et une entrée par distributeur. Chaque valeur porte sa source et un mot de confiance.

```
python -m gencube.configurator form-factor 6U
```

La longueur de rail demande de l'attention. La spécification donne 366,0 mm pour le 6U et le 12U. Exolaunch appelle 340,5 mm la longueur normale et 365,9 mm la longueur « XL ». Indiquez la longueur en millimètres dans vos échanges avec un fournisseur. Le 4U est une taille sur mesure : sa table ne comporte pas de limites de spécification et tire ses valeurs du distributeur.

## Votre propre carte ou équipement

```
python -m gencube.configurator new-part team.sensor-board --kind board -o team.sensor-board.yaml
python -m gencube.configurator check-part team.sensor-board.yaml
python -m gencube.configurator check-part team.sensor-board.yaml --install
```

`new-part` écrit une fiche modèle avec les champs dont le configurateur a besoin ; `--kind unit` donne le modèle d'un équipement hors de l'empilement. `check-part` valide le fichier, énumère ce qui manque et, pour une carte, indique quelle carte vierge d'adaptateur elle prendrait et combien de broches resteraient ouvertes. Une carte qui s'en tient aux broches du noyau n'a pas besoin d'adaptateur. `--install` enregistre un fichier valide dans le magasin privé, où le configurateur le retrouve par son identifiant. Ne placez le fichier dans `catalogue/parts/` que si la conception est du matériel ouvert.

## Configurations de référence

`examples/configurator/` contient trois missions : `ref-1u-gc-a.yaml`, `ref-3u-gc-a.yaml` et `ref-6u-gc-b.yaml`. Chacune emploie des cartes de matériel ouvert pour l'ordinateur et la radio, et des fiches sommaires de pièces du commerce pour le reste. Aucune n'emploie de propulsion, de récepteur GNSS ni de viseur d'étoiles. Au niveau public, chacune est déclarée incomplète, avec la liste des données de fabricants à téléverser. Les puissances de leurs tables de modes sont des valeurs provisoires supposées.

## Limites

- La liaison entre empilements GC-B est planifiée sans être réalisée, puisque le profil n'a pas fixé son connecteur ni ses broches.
- L'estimation du centre de gravité laisse de côté la structure et les panneaux, sauf s'ils figurent comme pièces avec une masse.
- Les valeurs thermiques et de courant par broche sont supposées tant que les cartes vierges d'adaptateur et la liaison d'empilement n'ont pas été mesurées.
- Les choix d'options sont essayés un par un lorsque le configurateur cherche un réglage qui lève un conflit.
- Le nombre « regroupé » des familles d'adaptateurs ne vaut que si chaque brochage est complet.
