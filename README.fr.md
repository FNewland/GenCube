# GenCube

English: [README.md](README.md)

GenCube est un outil de gamme de produits CubeSat pour des satellites 1U, 2U, 3U, 6U et 12U (le 4U comme taille sur mesure). Une équipe choisit une taille, une charge utile et des pièces du catalogue ; GenCube renvoie une conception déjà analysée, avec les bilans, les données d'interface et de harnais, les fichiers de fabrication des adaptateurs, les tables du logiciel de vol, une campagne d'essais, un dossier de lancement et des projets de dossiers canadiens préremplis, soumis à l'appréciation de l'autorité. Le but est de ne dépendre d'aucun fabricant en particulier.

Ce dépôt contient la phase 0 : le noyau commun. Les outils de catalogue, le configurateur, les analyses, la génération du logiciel de vol, les licences et le matériel s'appuient dessus.

## Contenu

| Chemin | Contenu |
|---|---|
| `src/gencube/core/` | Le paquet du noyau : modèles, vocabulaires, les deux niveaux de données, le contrôle de conflits d'empilement, les messages en anglais et en français. Importable seul ; dépend de `pydantic`, `pyyaml`, `jsonschema` |
| `src/gencube/cli.py` | La commande `gencube` |
| `schemas/` | Schémas JSON de tous les types de fichiers |
| `data/` | Profils d'épine dorsale GC-A et GC-B, classes de port, contrats de charge utile |
| `catalogue/` | Fiches publiques de pièces : conceptions de matériel ouvert avec brochage, et fiches de base de pièces commerciales |
| `examples/` | Un fichier de mission 1U et un 3U, un empilement avec conflit, une description de protocole |
| `tools/` | Outils d'alimentation des données et de documentation |
| `docs/` | `CORE_SCHEMA.fr.md` (tous les modèles et champs), `DATA_TIERS.fr.md` (données publiques et privées, téléversements), `CONTRIBUTING.md`, `BUILD_BRIEF.md` |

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
```

`--public-only` fait ignorer le magasin privé. Les identifiants, les clés et les options de la ligne de commande restent en anglais.

## Données publiques et privées

Le dépôt est public. Les brochages, les jeux de commandes et les plans tirés de documents de fabricants sont conservés dans un magasin privé hors du dépôt (`GENCUBE_PRIVATE`, par défaut `~/.gencube/private`). Chaque fiche de pièce indique lesquels de ses groupes de données sont complets et quel document du fabricant contient ce qui manque ; une conception qui repose sur des données manquantes est signalée comme incomplète, avec la liste de ce qu'il faut téléverser. `docs/DATA_TIERS.fr.md` explique les règles et les contrôles qui les font respecter.

## L'épine dorsale

Le profil `GC-A` (1U à 3U) est un empilement PC/104 avec un petit noyau traversant : I2C-A sur H1-41/43, un I2C-B redondant sur H1-23/21, CAN sur H1-1/3, 5 V sur H2-25/26, 3,3 V sur H2-27/28, masse sur H2-29 à 32, et un bus batterie à deux éléments sur H2-45/46. Toute autre broche est ouverte et ne passe jamais d'une carte à l'autre. Le profil `GC-B` (6U et 12U) relie des empilements courts par un harnais ou un fond de panier de correspondance et ajoute un second bus CAN, une ligne d'arrêt et un port de mise au point externe. Les cartes du catalogue rejoignent l'épine dorsale par l'une de trois cartes vierges d'adaptation (charge, alimentation, ordinateur), chacune avec un fichier de fabrication par carte.

## Licences

Code : MIT (`LICENSE`). Matériel : CERN-OHL-P v2. Données et documents publics : CC BY 4.0. Voir `LICENSES.md`.
