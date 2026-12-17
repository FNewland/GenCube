# Interface web de GenCube

English: [README.md](README.md)

`gencube web` ouvre la gamme dans un navigateur : une mission menée du configurateur aux tables du logiciel de vol, avec le résultat de chaque vérification sur un seul écran. L'interface appelle les mêmes fonctions que la ligne de commande et n'ajoute aucune analyse. Tout ce qu'elle affiche est une analyse ou une conception sur papier. Rien n'a été construit, alimenté, mesuré ni essayé sur du matériel.

## Démarrage

```
pip install -e ".[web]"
gencube web
```

La commande affiche l'adresse (`http://127.0.0.1:PORT/`, un port libre choisi au démarrage) et sert les pages jusqu'à Ctrl+C. Sans paquet installé, la lancer depuis la racine du dépôt : `PYTHONPATH=src python3 -m gencube.cli web`.

| Option | Effet |
|---|---|
| `--public-only` | Le dépôt privé n'est pas lu. Les pages ne contiennent que des données publiques |
| `--private DOSSIER` | Dépôt privé à employer (par défaut `GENCUBE_PRIVATE`, sinon `~/.gencube/private`) |
| `--mission FICHIER` | Mission ouverte au démarrage (par défaut : l'exemple détaillé 3U) |
| `--port N` | Port, lorsqu'un port fixe est voulu |
| `--workdir DOSSIER` | Dossier de travail pour les missions téléversées ou créées et les arborescences de logiciel de vol produites (par défaut `~/.gencube/web`). Il doit se trouver hors du dépôt |
| `--today AAAA-MM-JJ` | Date employée dans les sorties de réglementation et de spectre |
| `--open` | Ouvrir la page dans le navigateur par défaut |
| `--lang fr` | Langue des messages de la commande. Les pages ont leur propre sélecteur |
| `--host ADRESSE --allow-remote` | Servir une autre adresse que cet ordinateur. Voir ci-dessous |

L'interface est un outil pour une seule personne sur un seul ordinateur et n'a pas d'ouverture de session. Elle écoute sur `127.0.0.1`, refuse toute autre adresse sans `--allow-remote` et ne répond qu'aux requêtes adressées à cet ordinateur. Avec `--allow-remote`, quiconque atteint l'adresse peut lire les pages et enregistrer des données dans le dépôt privé. Elle ne charge rien depuis le réseau : styles, script et dessins proviennent du paquet, et les polices sont celles du système.

## Mots de résultat

Chaque résultat est un mot accompagné d'un symbole ; la couleur ne fait que l'appuyer.

| Mot | Signification |
|---|---|
| ✓ satisfait | À l'intérieur de la limite, avec la marge demandée par la politique |
| △ marginal | À l'intérieur de la limite, avec moins de marge que la politique n'en demande |
| ✕ ne satisfait pas | Hors de la limite |
| ? inconnu | Une donnée d'entrée manque. La page indique ce qu'il faut définir ou téléverser |
| ⊘ ne peut pas être vérifié | Données non chargées, cas hors des tables, ou outil qui n'a pas pu s'exécuter |
| · sans verdict | Un produit sans réussite ni échec : une liste, une ébauche, une recommandation |
| – sans objet | La vérification ne s'applique pas à la mission |

Une valeur manquante n'est jamais affichée comme « satisfait ». Un empilement vérifié avec des masses de cartes supposées est « inconnu » même si ses marges sont positives, et une réalisation d'adaptateur sans erreur mais dont une broche d'alimentation n'a pas été vérifiée « ne peut pas être vérifiée ».

## Pages

| Page | Ce qu'elle montre | Fonctions des paquets employées |
|---|---|---|
| Missions | L'exemple détaillé, les configurations de référence et les autres exemples ; un fichier ouvert par son chemin, téléversé ou créé à partir d'un formulaire (taille, orbite, profil, pièces). La bande d'état donne le résultat de chacune des huit étapes pour la mission courante | `core` (modèle de mission et lecture) |
| Catalogue | Les pièces filtrées par catégorie, fabricant, complétude des données et statut d'exportation. La page d'une pièce énumère chaque groupe de données avec son état, le niveau qui le contient et la liste « définir ou téléverser », le statut d'exportation et le brochage. Lorsque le dépôt privé est employé, un formulaire y enregistre des valeurs saisies ou un document du fabricant | `core.part_status`, `template_for`, `import_overlay`, `PrivateStore.attach` |
| Vue d'ensemble | Taille, orbite, profil, bande d'état, premières lignes ouvertes de chaque étape, fichiers de la mission, pièces | toutes les étapes |
| Construire | La mission et l'orbite, les besoins de la charge utile par rapport au contrat de charge utile, et les pièces. Le choix d'une fonction liste chaque pièce du catalogue qui la remplit, essayée dans une copie de la mission : convient, convient avec une réserve, indéterminé (données manquantes), vérification impossible ou conflit, avec les constats qu'elle ajouterait et ceux qu'elle lèverait. Une pièce en conflit peut quand même être choisie. Les pièces s'ajoutent, se remplacent, se déplacent dans la pile et se retirent, et leurs options se fixent. Seules les missions du dossier de travail sont modifiées ; un exemple y est d'abord copié | `configurator.configure` sur la mission telle qu'elle est et sur chaque essai |
| Modes et liaisons | La table des modes (une colonne par mode, une ligne par unité, en watts, avec la part de l'orbite), le harnais, le plan radio et les stations au sol, chacun enregistré comme un tableau entier. Une valeur inchangée garde sa note ; un nombre saisi est écrit comme supposé | le fichier de mission, vérifié par `MissionProject` avant écriture |
| Épine dorsale et empilement | Plan des broches des connecteurs H1 et H2 avec les broches du noyau ; pour chaque carte, les broches conformes, reliées, laissées ouvertes ou en conflit ; la proposition d'adaptateur et sa carte vierge ; la vue de côté de l'empilement avec le pas, les adaptateurs, les attaches proposées, la charge utile et la réserve ; adresses de bus, résistances de tirage et terminaisons | `configurator.configure`, `core.check_stack` |
| Adaptateurs | Chaque réalisation d'adaptateur vérifiée par rapport à sa carte vierge : résultat, constats, plan de connexion, fichier de réalisation et fichiers produits de la carte vierge (liste d'équipotentielles, nomenclature, dessin, fichier de carte) | `hw.apply_build`, `hw.export` |
| Mécanique | Par empilement : stations, travées, marges du joint et en fréquence, premier mode, attaches données et proposées. Un formulaire relance la vérification avec des masses de travail et des hauteurs d'attache | `mech.mission.stations_from_mission`, `mech.envelope.check_stack` |
| Analyse | Les vérifications d'enveloppe (orbite, puissance, thermique, liaisons, durée de vie et retrait, rayonnement, structure) avec valeur, limite, marge, confiance et hypothèses ; la charge de chaque mode face à la puissance produite ; le temps de décroissance selon l'altitude à activité solaire faible, moyenne et forte, avec la ligne des cinq ans | `analysis.resolve`, `analysis.check`, `lifetime.decay_curve` |
| Documents | Les 14 documents produits et le rapport de conception, lus dans le navigateur en anglais ou en français, téléchargés en Markdown ou en YAML | `generate.build_all`, `configurator.to_markdown` |
| Réglementation | Voie de licence avec les raisons, calendrier des dépôts, liste de contrôle des débris règle par règle, dépôts avec le nombre de champs remplis, manquants et à rédiger, et chaque champ vide avec le chemin qui le complète. Ébauches à faire évaluer par l'organisme de réglementation | `regulatory.build_context`, `build_pack` |
| Spectre | Liaisons, largeur de bande nécessaire et désignation d'émission, bandes candidates. Les données d'occupation proviennent du dépôt privé lorsque quelque chose y est importé ; sinon de l'échantillon synthétique du dépôt, marqué SYNTHÉTIQUE sur la page | `spectrum.search` |
| Logiciel de vol | Unités avec bus et adresse, unités reposant sur des fiches de substitution, table des modes, dictionnaire des commandes et de la télémesure, fichier XTCE et autres tables produites en téléchargement | `fsw.mission.generate_mission` |
| Constats | Chaque ligne de la chaîne qui n'est pas close, par étape, avec la valeur à l'appui et ce qu'il faut définir ensuite ; les décomptes par résultat ; la liste en Markdown | toutes les étapes |

## Fichiers d'accompagnement

Un fichier de mission se lit avec jusqu'à trois fichiers placés à côté : le fichier d'ingénierie (`engineering.yaml`), les données réglementaires (`regulatory_inputs.yaml`) et les liaisons du logiciel de vol (`fsw_bindings.yaml`). L'interface les trouve par les noms qu'emploient les exemples, et la page de vue d'ensemble accepte d'autres chemins. Une étape privée de son fichier d'accompagnement s'exécute avec ce que contiennent le fichier de mission et le catalogue, le signale, et laisse inconnues les valeurs manquantes.

## Les deux niveaux de données

Avec `--public-only`, aucune valeur privée n'atteint une page : le catalogue, les vérifications, le profil d'organisation et les données d'occupation sont lus dans le dépôt public seulement. Sans cette option, les pages affichent les valeurs privées que le dépôt privé contient, marquées « privé ». Garder les captures d'écran et les pages enregistrées dans ce mode hors du dépôt public. Les valeurs saisies sur la page d'une pièce passent par `import_overlay` vers le dépôt privé ; rien dans l'interface n'écrit dans le catalogue public.

## Ce qu'elle ne fait pas

- La page de construction modifie la mission, l'orbite, les besoins de la charge utile et les pièces ; la page « Modes et liaisons » modifie la table des modes, le harnais, le plan radio et les stations au sol. Le lancement, la voie réglementaire, le texte du concept d'opérations et le choix d'un adaptateur se modifient encore à la main dans le fichier de mission, et les pages suivent le fichier.
- Une pièce candidate est essayée à un seul endroit : une carte de pile au sommet de la pile, une autre pièce hors de la pile. Une autre position peut changer le résultat.
- Avec les seules données publiques, la plupart des candidates donnent « indéterminé » ou « vérification impossible », car les fiches publiques ne contiennent pas de tables de broches. Les conflits de broches, d'adresses de bus et d'alimentations apparaissent une fois ces valeurs dans le dépôt privé.
- Elle n'exécute pas les grilles d'enveloppe (`gencube analysis run`), n'importe pas de données d'occupation, n'écrit pas de profil d'organisation, ne produit pas de CAO et ne lance pas les vérifications KiCad. Employer la ligne de commande.
- Elle n'écrit pas les documents produits ni le dossier réglementaire dans un dossier ; elle les sert pour la lecture et le téléchargement.
- Elle ne compile pas le logiciel de vol produit et ne vérifie pas le FPP.
- Elle ne soumet rien à un organisme de réglementation et ne choisit aucune fréquence.
- Elle ne garde aucun historique des exécutions. Chaque page est calculée à partir des fichiers tels qu'ils sont, et recalculée lorsqu'un fichier change.

## Captures d'écran

`tools/capture_gui.py` démarre l'interface sur l'exemple détaillé 3U avec le niveau public seulement, capture chaque page à 1440 px (trois d'entre elles en français aussi) dans `docs/gui/screenshots/` et écrit `manifest.json`. Il lui faut Playwright avec une version de Chromium.

```
PYTHONPATH=src python3 tools/capture_gui.py
```

## Essais

`tests/web/` produit chaque page pour l'exemple détaillé et la mission de référence 6U dans les deux langues, et vérifie qu'un inconnu n'est jamais affiché comme une réussite, que les valeurs privées restent hors des pages du niveau public, et que la commande refuse une adresse autre que cet ordinateur sans `--allow-remote`.
