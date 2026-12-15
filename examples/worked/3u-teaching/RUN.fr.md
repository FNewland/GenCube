# Exemple détaillé, mission 3U d'enseignement : comment l'exécuter

English: [RUN.md](RUN.md). Résultats : [FINDINGS.fr.md](FINDINGS.fr.md).

Ce dossier contient une mission menée à travers toute la chaîne GenCube : configurateur, montages d'adaptateur, vérification de l'empilement, analyse d'enveloppe, documents, dossier réglementaire, recherche de fréquences et tables du logiciel de vol. Tout le contenu de `out/` a été écrit par les commandes ci-dessous et par rien d'autre. Il s'agit d'analyse et de conception sur papier. Aucune carte, cage ou logiciel décrit ici n'a été construit, alimenté, mesuré ni mis en orbite.

## Entrées

| Fichier | Contenu |
|---|---|
| `mission.yaml` | La mission (`gencube.mission/1`) : taille, orbite, pièces du catalogue public, allocation de la charge utile, table des modes, plan radio |
| `engineering.yaml` | Les valeurs de travail que le catalogue public ne contient pas (`gencube.engineering/1`) : masses, classes thermiques, capacité de la batterie, station sol, volumes de données |
| `regulatory_inputs.yaml` | Ce dont les dépôts ont besoin en plus du fichier de mission (`gencube.regulatory_inputs/1`). Aucun profil d'organisation n'est utilisé ; ses champs restent donc vides |
| `fsw_bindings.yaml` | La fiche d'équipement utilisée par chaque équipement (`gencube.fsw.bindings/1`). Toutes les fiches rattachées ici sont des fiches synthétiques de remplacement |
| `altitude_trade.py` | Un court script qui lit le temps de décroissance à plusieurs altitudes dans la table de durée de vie de `gencube.analysis` |

Chaque valeur marquée `confidence: assumed` dans les deux premiers fichiers porte une note qui en donne la raison. Un réglage simple qui ne peut pas porter de note a un commentaire commençant par `assumed:`. Les identifiants, les clés, les options et les notes des fichiers d'entrée restent en anglais.

## Avant de commencer

Travailler depuis la racine du dépôt, avec Python 3.11 ou plus récent et les paquets de `pyproject.toml` installés. Installer GenCube (`pip install -e .`, puis `gencube` remplace `python3 -m gencube.cli` ci-dessous) ou définir le chemin :

```
export PYTHONPATH=src
```

Rien n'utilise le réseau. `--public-only` écarte le magasin privé ; les sorties viennent donc du dépôt seul. Là où une commande écrirait la date du jour, la date est fixée sur la ligne de commande (`--today 2026-12-15`), afin que les sorties ne changent pas d'un jour à l'autre.

## Commandes, dans l'ordre

Pour vérifier que vous reproduisez les sorties versées au dépôt, supprimer d'abord `out/` (`rm -r examples/worked/3u-teaching/out`), exécuter le bloc, puis comparer avec `git status` ou `git diff` : il ne doit y avoir aucun changement. Pour garder la copie du dépôt et écrire ailleurs, donner un autre dossier à `OUT`.

```sh
EX=examples/worked/3u-teaching
OUT=$EX/out
mkdir -p $OUT/hw $OUT/mech $OUT/analysis $OUT/spectrum

# 1. Configurateur : rapport de conception (YAML, anglais, français) et un fichier de montage d'adaptateur par carte dotée d'une table de broches
python3 -m gencube.cli --public-only configurator design $EX/mission.yaml -o $OUT/design --adapters

# 2. Constructeur matériel : chaque montage d'adaptateur vérifié par rapport à sa carte vierge
python3 -m gencube.cli hw build --public-only $OUT/design/adapters/acubesat.obc-adcs.v2-5.gc-a.yaml > $OUT/hw/acubesat.obc-adcs.v2-5.gc-a.build.en.txt  # exit 2
python3 -m gencube.cli --lang fr hw build --public-only $OUT/design/adapters/acubesat.obc-adcs.v2-5.gc-a.yaml > $OUT/hw/acubesat.obc-adcs.v2-5.gc-a.build.fr.txt  # exit 2
python3 -m gencube.cli hw build --public-only $OUT/design/adapters/libre-space.satnogs-comms.v0-3.gc-a.yaml > $OUT/hw/libre-space.satnogs-comms.v0-3.gc-a.build.en.txt  # exit 2
python3 -m gencube.cli --lang fr hw build --public-only $OUT/design/adapters/libre-space.satnogs-comms.v0-3.gc-a.yaml > $OUT/hw/libre-space.satnogs-comms.v0-3.gc-a.build.fr.txt  # exit 2

# 3. Vérification mécanique de l'empilement : avec le catalogue seul, avec les masses de travail d'engineering.yaml, puis avec l'attache qu'elle propose
python3 -m gencube.cli mech check-stack $EX/mission.yaml > $OUT/mech/check-stack.1-catalogue-masses.en.txt  # exit 1
python3 -m gencube.cli --lang fr mech check-stack $EX/mission.yaml > $OUT/mech/check-stack.1-catalogue-masses.fr.txt  # exit 1
python3 -m gencube.cli mech check-stack $EX/mission.yaml --masses 184,80,200,90 > $OUT/mech/check-stack.2-working-masses.en.txt  # exit 1
python3 -m gencube.cli --lang fr mech check-stack $EX/mission.yaml --masses 184,80,200,90 > $OUT/mech/check-stack.2-working-masses.fr.txt  # exit 1
python3 -m gencube.cli mech check-stack $EX/mission.yaml --masses 184,80,200,90 --tie 41.1 > $OUT/mech/check-stack.3-with-tie.en.txt
python3 -m gencube.cli --lang fr mech check-stack $EX/mission.yaml --masses 184,80,200,90 --tie 41.1 > $OUT/mech/check-stack.3-with-tie.fr.txt

# 4. Analyse d'enveloppe de la conception, et temps de décroissance selon l'altitude, lu dans la même table
python3 -m gencube.cli analysis check $OUT/design/worked-3u-teaching.design.yaml -e $EX/engineering.yaml > $OUT/analysis/check.en.txt  # exit 1
python3 -m gencube.cli --lang fr analysis check $OUT/design/worked-3u-teaching.design.yaml -e $EX/engineering.yaml > $OUT/analysis/check.fr.txt  # exit 1
python3 $EX/altitude_trade.py $OUT/design/worked-3u-teaching.design.yaml $EX/engineering.yaml > $OUT/analysis/altitude_trade.txt

# 5. Les 14 documents générés, en anglais et en français
python3 -m gencube.cli generate $OUT/design/worked-3u-teaching.design.yaml -e $EX/engineering.yaml -o $OUT/documents

# 6. Dossier réglementaire : filière, calendrier, vérification des débris et une ébauche par dépôt
python3 -m gencube.cli regulatory pack $EX/mission.yaml --inputs $EX/regulatory_inputs.yaml --engineering $EX/engineering.yaml --design $OUT/design/worked-3u-teaching.design.yaml --today 2026-12-15 -o $OUT/regulatory

# 7. Recherche de fréquences sur des données d'exemple SYNTHÉTIQUES, et désignation d'émission de chaque liaison
python3 -m gencube.cli spectrum search $EX/mission.yaml --inputs $EX/regulatory_inputs.yaml --use satnogs=data/spectrum/samples/satnogs_transmitters_SYNTHETIC.json --today 2026-12-15 -o $OUT/spectrum/search.SYNTHETIC-sample-data.en.md
python3 -m gencube.cli --lang fr spectrum search $EX/mission.yaml --inputs $EX/regulatory_inputs.yaml --use satnogs=data/spectrum/samples/satnogs_transmitters_SYNTHETIC.json --today 2026-12-15 -o $OUT/spectrum/search.SYNTHETIC-sample-data.fr.md
python3 -m gencube.cli spectrum emission GMSK 9600 > $OUT/spectrum/emission.ttc.en.txt
python3 -m gencube.cli --lang fr spectrum emission GMSK 9600 > $OUT/spectrum/emission.ttc.fr.txt
python3 -m gencube.cli spectrum emission QPSK 1000000 --coding-rate 0.5 > $OUT/spectrum/emission.data-down.en.txt
python3 -m gencube.cli --lang fr spectrum emission QPSK 1000000 --coding-rate 0.5 > $OUT/spectrum/emission.data-down.fr.txt

# 8. Tables du logiciel de vol, base de données sol et simulateurs, avec des fiches d'équipement de remplacement
python3 -m gencube.cli --public-only fsw mission $EX/mission.yaml --bindings $EX/fsw_bindings.yaml -o $OUT/fsw/en
python3 -m gencube.cli --public-only --lang fr fsw mission $EX/mission.yaml --bindings $EX/fsw_bindings.yaml -o $OUT/fsw/fr
```

Code de retour : une ligne qui se termine par `# exit 1` ou `# exit 2` renvoie ce code, et c'est le résultat attendu. `hw build` renvoie 2 quand il ne trouve aucune erreur mais n'a pas pu tout vérifier (ici, les broches d'alimentation n'ont pas de tension enregistrée). `mech check-stack` renvoie 1 quand l'empilement est hors de l'enveloppe ou qu'une masse manque. `analysis check` renvoie 1 quand au moins une vérification ne respecte pas sa limite. Toutes les autres lignes renvoient 0.

## Où vont les sorties

| Dossier de `out/` | Écrit par | Contenu |
|---|---|---|
| `design/` | étape 1 | Rapport de conception en YAML, en anglais et en français ; `adapters/` contient un fichier de montage par carte dotée d'une table de broches publique |
| `hw/` | étape 2 | Résultat de la vérification de chaque montage d'adaptateur, en anglais et en français |
| `mech/` | étape 3 | Vérification de l'empilement en trois passes, en anglais et en français |
| `analysis/` | étape 4 | Vérification d'enveloppe, en anglais et en français ; `altitude_trade.txt` |
| `documents/` | étape 5 | Les 14 documents, chacun en `.en.md`, `.fr.md` et `.yaml` |
| `regulatory/` | étape 6 | `en/` et `fr/` : filière, calendrier, vérification des débris, index et neuf ébauches de dépôt ; `values/` : chaque champ avec son état |
| `spectrum/` | étape 7 | Recherche de fréquences sur des données d'exemple synthétiques, et désignations d'émission |
| `fsw/en/`, `fsw/fr/` | étape 8 | Liste des équipements, table des modes, squelette de la table des limites, dictionnaire, correspondance PUS-C, fichier XTCE, squelettes F Prime, simulateurs |

Trois sortes de contenu ne sont pas réelles et sont signalées là où elles apparaissent :

- Les enregistrements d'occupation de l'étape 7 viennent de `data/spectrum/samples/satnogs_transmitters_SYNTHETIC.json`. Ils sont inventés. La sortie de la recherche nomme sa source « SatNOGS DB » parce que c'est le format du fichier ; les enregistrements eux-mêmes portent le mot SYNTHETIC, et les noms de fichier de `out/spectrum/` le disent aussi. Ne pas les utiliser dans un dépôt.
- Chaque fiche d'équipement de l'étape 8 est une fiche synthétique de remplacement. `units.yaml` marque chacune par `stand_in: true`, et les fichiers `report.yaml` et `README.md` de l'arborescence indiquent que la configuration est incomplète pour cette raison.
- Les dépôts de l'étape 6 sont des ébauches que l'autorité de réglementation évaluera. Les champs que personne n'a renseignés restent vides et sont listés avec le chemin à compléter.

## L'essai

`tests/test_worked_example.py` lit le bloc de commandes de `RUN.md`, l'exécute dans un dossier temporaire et compare chaque fichier avec `out/`. Après un changement d'une entrée ou de l'outil, exécuter de nouveau le bloc et verser le nouveau `out/` au dépôt.
