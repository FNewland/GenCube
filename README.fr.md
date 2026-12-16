# GenCube

English: [README.md](README.md)

GenCube est un outil de gamme de produits CubeSat pour des satellites 1U, 2U, 3U, 6U et 12U (le 4U comme taille sur mesure). Une équipe choisit une taille, une charge utile et des pièces du catalogue ; GenCube renvoie une conception déjà analysée, avec les bilans, les données d'interface et de harnais, les fichiers de fabrication des adaptateurs, les tables du logiciel de vol, une campagne d'essais, un dossier de lancement et des projets de dossiers canadiens préremplis, soumis à l'appréciation de l'autorité. Le but est de ne dépendre d'aucun fabricant en particulier.

Ce dépôt contient le noyau commun et les paquets qui s'appuient dessus. Chaque résultat est une analyse ou une conception sur papier. Aucune carte, aucune cage ni aucun logiciel de vol décrit ici n'a été fabriqué, alimenté, mesuré ou mis en vol.

## Contenu

| Chemin | Contenu |
|---|---|
| `src/gencube/core/` | Le paquet du noyau : modèles, vocabulaires, les deux niveaux de données, le contrôle de conflits d'empilement, les messages en anglais et en français. Importable seul ; dépend de `pydantic`, `pyyaml`, `jsonschema` |
| `src/gencube/configurator/` | À partir d'un fichier de mission : ordre d'empilement, réalisations d'adaptateur, adresses de bus, liste de harnais, cumul de masse et de puissance, rapport de conception (`gencube.design/1`) |
| `src/gencube/analysis/` | Tables d'enveloppe précalculées (orbite, puissance, thermique, liaison, durée de vie, radiations, structure) et consultation d'une conception dans ces tables |
| `src/gencube/generate/` | Bilans, document d'interface électrique, liste de harnais, campagne d'essais et dossier de lancement, en anglais et en français |
| `src/gencube/regulatory/`, `src/gencube/spectrum/` | Projets de dossiers canadiens, contrôle des règles sur les débris, attributions de fréquences et désignations d'émission |
| `src/gencube/fsw/` | Fiches de protocole d'équipement et générateurs de gestionnaires F Prime, de tables XTCE et PUS-C, de simulateurs |
| `src/gencube/hw/`, `hardware/electrical/` | Carte mère de banc et trois cartes vierges d'adaptation sous forme de descriptions, vérifications de liste d'interconnexions et de fichiers de montage, fichiers générés |
| `src/gencube/mech/`, `hardware/mechanical/` | Cage d'empilement, adaptateur d'extrémité, attache intermédiaire et plateau d'équipement sous forme de pièces paramétriques, avec le modèle structural de l'empilement |
| `src/gencube/web/` | Interface web locale pour tous les paquets (`gencube web`), en anglais et en français ; guide dans `docs/gui/README.fr.md` |
| `src/gencube/cli.py` | La commande `gencube` ; chaque paquet est une sous-commande |
| `schemas/` | Schémas JSON de tous les types de fichiers |
| `data/` | Profils d'épine dorsale GC-A et GC-B, classes de port, contrats de charge utile, tables d'enveloppe, niveaux des fournisseurs, données réglementaires et mécaniques |
| `catalogue/` | Fiches publiques de pièces : conceptions de matériel ouvert avec brochage, pièces mécaniques GenCube, et fiches de base de pièces commerciales |
| `examples/` | Fichiers de mission, les trois configurations de référence avec leurs rapports, et des exemples par paquet. `examples/worked/3u-teaching/` mène une mission à travers toute la chaîne, avec les commandes (`RUN.fr.md`) et ce que montrent les résultats (`FINDINGS.fr.md`) |
| `tools/` | Outils d'alimentation des données et de documentation |
| `docs/` | `CORE_SCHEMA.fr.md`, `DATA_TIERS.fr.md`, `CONTRIBUTING.md`, `BUILD_BRIEF.md`, et un dossier par paquet |

## État

| Partie | État |
|---|---|
| Tables d'enveloppe et bilans | Analyse seulement. Chaque table donne ses hypothèses et leur niveau de confiance. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée |
| Modèle structural de l'empilement, pièces mécaniques | Analyse et conception paramétrique seulement. Rien n'a été usiné, assemblé ni soumis aux vibrations. La raideur et l'amortissement des joints sont supposés tant qu'ils ne sont pas mesurés |
| Carte mère de banc et cartes vierges d'adaptation | Descriptions de cartes avec vérifications de liste d'interconnexions et fichiers de placement non routés. Ni schéma, ni carte routée, rien de fabriqué ni d'alimenté. Deux hauteurs de corps de connecteur du bilan de hauteur des adaptateurs sont des estimations |
| Générateurs de logiciel de vol | Le FPP généré a été vérifié avec `fpp-check`. Le C++ généré n'a pas été compilé, et rien n'a tourné sur un processeur ni face à un équipement réel |
| Données de protocole et de brochage | Lues dans les documents par extraction de texte, sauf mention contraire dans la fiche. Vérifier chacune dans le document du fabricant avant usage |
| Sorties réglementaires | Projets soumis à l'appréciation de l'autorité. Les règles citées ne sont pas garanties et doivent être vérifiées auprès de l'autorité concernée |

Une vérification conforme porte sur une description. Une valeur que personne n'a fournie est signalée comme inconnue, avec ce qu'il faut définir ou téléverser.

## Installation

```
pip install -e ".[dev]"
```

Python 3.11 ou plus récent. Rien n'emploie le réseau à l'exécution.

## Utilisation

```
gencube --lang fr validate examples/mission_1u.yaml          # contrôler un fichier de mission et lister les données manquantes
gencube --lang fr check stack examples/stack_conflict.yaml   # contrôle des broches, des bus et des masses, avec propositions d'adaptateur
gencube --lang fr data status --incomplete                   # ce qui manque par pièce, et le document qui le contient
gencube --lang fr data template PIÈCE -o piece.yaml          # fichier à remplir pour les données manquantes d'une pièce
gencube --lang fr data import piece.yaml                     # ranger le fichier rempli dans le magasin privé
gencube --lang fr data attach PIÈCE document.pdf             # conserver un document de fabricant dans le magasin privé
gencube schema export                                        # réécrire schemas/

gencube --lang fr configurator design MISSION -o SORTIE --adapters      # rapport de conception et fichiers de réalisation d'adaptateur
gencube --lang fr analysis check SORTIE/ID.design.yaml -e INGENIERIE    # consulter la conception dans les tables d'enveloppe
gencube generate SORTIE/ID.design.yaml -e INGENIERIE -o DOCUMENTS       # bilans, interfaces, campagne d'essais, dossier de lancement
gencube --lang fr regulatory debris MISSION --inputs DONNEES            # contrôle des règles sur les débris ; pack écrit les projets de dossiers
gencube --lang fr fsw mission MISSION --bindings RATTACHEMENTS -o SORTIE  # tables et squelettes du logiciel de vol
gencube --lang fr hw check                                              # vérifications des descriptions de cartes
gencube --lang fr hw build MONTAGE.yaml                                 # vérifier un fichier de montage d'adaptateur
gencube --lang fr mech check-stack MISSION                              # contrôle structural de l'empilement
gencube web                                                             # la même chaîne dans un navigateur, sur cet ordinateur seulement (pip install -e ".[web]")
```

Chaque paquet a son guide dans `docs/`. `--public-only` fait ignorer le magasin privé. Les identifiants, les clés et les options de la ligne de commande restent en anglais.

## Données publiques et privées

Le dépôt est public. Les brochages, les jeux de commandes et les plans tirés de documents de fabricants sont conservés dans un magasin privé hors du dépôt (`GENCUBE_PRIVATE`, par défaut `~/.gencube/private`). Chaque fiche de pièce indique lesquels de ses groupes de données sont complets et quel document du fabricant contient ce qui manque ; une conception qui repose sur des données manquantes est signalée comme incomplète, avec la liste de ce qu'il faut téléverser. `docs/DATA_TIERS.fr.md` explique les règles et les contrôles qui les font respecter.

## L'épine dorsale

Le profil `GC-A` (1U à 3U) est un empilement PC/104 avec un petit noyau traversant : I2C-A sur H1-41/43, un I2C-B redondant sur H1-23/21, CAN sur H1-1/3, 5 V sur H2-25/26, 3,3 V sur H2-27/28, masse sur H2-29 à 32, et un bus batterie à deux éléments sur H2-45/46. Toute autre broche est ouverte et ne passe jamais d'une carte à l'autre. Le profil `GC-B` (6U et 12U) relie des empilements courts par un harnais ou un fond de panier de correspondance et ajoute un second bus CAN, une ligne d'arrêt et un port de mise au point externe. Les cartes du catalogue rejoignent l'épine dorsale par l'une de trois cartes vierges d'adaptation (charge, alimentation, ordinateur), chacune avec un fichier de fabrication par carte.

## Licences

Code : MIT (`LICENSE`). Matériel : CERN-OHL-P v2. Données et documents publics : CC BY 4.0. Voir `LICENSES.md`.
