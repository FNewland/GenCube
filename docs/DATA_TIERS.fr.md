# Niveaux de données et mécanisme de téléversement

GenCube conserve ses données à deux endroits. Le dépôt est public. Une partie de ce dont une conception a besoin provient de documents de fabricants dont les conditions n'ont pas été vérifiées ; cette partie reste sur la machine de l'utilisateur.

## Les deux niveaux

| Niveau | Emplacement | Contenu |
|---|---|---|
| Public | `catalogue/` et `data/` dans le dépôt | Code, schémas, profils GC-A et GC-B, classes de port, contrats de charge utile ; fiches des conceptions de matériel ouvert avec leur brochage et leur licence ; faits de base sur les pièces commerciales (fabricant, modèle, catégorie, masse, dimensions, adresse de la source) |
| Privé | Un répertoire hors du dépôt | Brochages, limites électriques, jeux de commandes et plans tirés de documents de fabricants ; les documents eux-mêmes ; les profils d'organisation |

Le magasin privé est le répertoire désigné par la variable d'environnement `GENCUBE_PRIVATE`, ou `~/.gencube/private` si elle n'est pas définie. L'option `--private DIR` de la ligne de commande l'emporte sur les deux. Son organisation :

```
<magasin privé>/
  parts/<id>.yaml          données privées de pièce (surcouche d'une fiche publique, ou fiche entière)
  protocols/<id>.yaml      jeux de commandes privés
  adapters/<id>.yaml       fichiers d'adaptateur privés
  documents/<pièce>/<fichier>  documents de fabricants joints
  documents/index.yaml     liste des documents joints, avec leur empreinte SHA-256
```

Les PDF de fabricants, le code source de fabricants et les données personnelles ne sont jamais versés au dépôt. Le fichier `.gitignore` écarte les noms habituels, et les règles ci-dessous n'en dépendent pas.

## Comment le chargeur combine les niveaux

`gencube.core.Catalogue` lit une fiche dans les deux niveaux et les fusionne champ par champ :

- Les tables de correspondance fusionnent clé par clé. Un brochage est une table indexée par nom de broche ; un fichier privé peut donc ajouter le brochage à une fiche publique de base, ou remplacer une seule broche.
- Les listes et les valeurs simples sont remplacées en entier.
- `null` dans le fichier privé supprime la clé.

Chaque valeur de la fiche chargée porte un `tier` : `private` si elle vient du fichier privé (ou se trouve dans une partie de la fiche que le fichier privé a touchée), `public` sinon. La source et la confiance sont conservées telles qu'enregistrées. Une fiche qui n'existe que dans le magasin privé est entièrement privée.

Une référence `{ref: ...}` à une valeur privée donne une valeur privée. Quand le magasin privé est désactivé (`--public-only`, ou `Catalogue(use_private=False)`), le chargeur ne voit que le niveau public, soit ce que voit un clone neuf du dépôt.

## Ce qui empêche les données privées d'atteindre le dépôt

- Le magasin privé refuse de s'ouvrir si son chemin se trouve dans le dépôt, y compris par un lien symbolique.
- Chaque écriture du magasin privé est contrôlée pour rester dans le magasin.
- L'écriture publique (`Catalogue.write_public`) refuse une fiche qui contient une valeur privée, ainsi qu'une fiche chargée avec une surcouche privée. Les copies d'une telle fiche sont refusées aussi, puisque chaque valeur porte son niveau.
- Le chargeur refuse un fichier du dépôt qui marque une valeur `tier: private`.
- Un test (`tests/test_store.py`) parcourt ces chemins, puis cherche les valeurs privées dans l'arborescence du dépôt.
- Un autre test vérifie qu'aucune pièce commerciale de `catalogue/parts/` ne porte de brochage.

## Complétude

Chaque fiche de pièce indique, pour sept groupes de données, si les données sont `complete`, `partial`, `missing` ou `not_applicable` :

| Groupe | Sections de la fiche |
|---|---|
| `pins` | `stack`, `connectors`, `ports` |
| `electrical_limits` | `power`, `buses` |
| `grounding` | `grounding` |
| `command_set` | `protocol` |
| `mechanical_drawing` | `mechanical` |
| `thermal_limits` | `thermal` |
| `inhibits` | `inhibits` |

Pour chaque groupe incomplet, `needs_upload` énumère ce qui manque, le titre du document du fabricant qui le contient et le moyen d'obtenir ce document (`vendor_download`, `vendor_request`, `with_purchase`, `nda`, `open_repository`, `measure`, `unknown`).

Un brochage lu par extraction de texte est enregistré avec la confiance `extracted` et son groupe reste `partial`, avec l'élément `verify_pin_table`, jusqu'à ce que quelqu'un l'ait vérifié par rapport au document.

Une conception qui emploie une pièce dont un groupe est partiel ou manquant est signalée comme incomplète, avec la liste de ce qu'il faut téléverser. La fonction du noyau est `design_completeness(catalogue, part_ids, groups)`. Le contrôle d'empilement l'appelle pour les groupes `pins`, `electrical_limits` et `grounding` ; `gencube validate MISSION` l'appelle pour tous les groupes.

## Les quatre commandes

Toutes acceptent `--lang en` ou `--lang fr`.

### `gencube data status [--part ID] [--incomplete]`

Affiche, par pièce, l'état de chaque groupe de données, l'endroit où les données sont conservées (catalogue public, magasin privé, ou aucune donnée), ce qui manque et le document du fabricant qui le contient, ainsi que les documents déjà joints.

```
$ gencube --lang fr data status --part gomspace.nanopower-p31u
gomspace.nanopower-p31u  (GomSpace NanoPower P31u)
  brochages : partiel [magasin privé]
      - vérification du brochage extrait par rapport au document ; document : NanoPower P31u Datasheet ; à demander au fabricant
  mise à la masse : manquant [aucune donnée]
      - schéma de masse et liaison des trous de fixation ; document : NanoPower P31u Datasheet ; à demander au fabricant
  ...
```

### `gencube data template PIÈCE [-o FICHIER]`

Écrit un fichier YAML à remplir pour les groupes partiels ou manquants de la pièce. Le fichier ne contient que des sections vides ; la forme de chaque entrée est montrée en commentaire. Un gabarit laissé tel quel n'importe rien.

### `gencube data import FICHIER [--source-title T] [--source-rev R] [--source-url U]`

Valide le fichier rempli par rapport au schéma et le range dans le magasin privé. Le fichier doit nommer le document d'où viennent les valeurs, sous `provenance.source` ou avec `--source-title` ; un fichier sans source est refusé. La source et la confiance déclarée sont portées sur chaque broche, valeur et plage qui n'en nomme pas. Une importation s'ajoute à ce que le magasin privé contient déjà pour la pièce. Quand un groupe est rempli, mettez à jour son `status` sous `completeness` dans le fichier.

### `gencube data attach PIÈCE DOCUMENT [--title T]`

Copie un document dans `documents/<pièce>/` du magasin privé et enregistre son empreinte SHA-256, sa taille et la date. Le document n'est pas analysé et ne remplit aucune valeur ; il est là pour que la personne suivante puisse vérifier les valeurs enregistrées.

## Alimenter le magasin privé à partir des notes de recherche

`tools/import_research.py DOSSIER_RECHERCHE --matrix MATRICE_BROCHES.csv --headlines` convertit les blocs YAML des notes de recherche sur les fabricants en fiches de pièce privées, avec la référence de source de la note sur chaque fiche et la confiance `extracted` (ou `second_hand` quand la note le dit). Avec `--headlines`, il écrit aussi la fiche publique de base de chaque pièce qui est une colonne de la matrice de broches. Il affiche le nombre de fiches et de broches importées et énumère ce qu'il n'a pas pu analyser.

`tools/seed_open_hardware.py NOTE_08.md` écrit les fiches publiques des conceptions de matériel ouvert, chacune avec la licence de sa conception.
