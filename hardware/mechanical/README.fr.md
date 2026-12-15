# Adaptateurs mécaniques GenCube

**Statut : conceptions et analyses de matériel ouvert, non construites, non vérifiées, pas pour le vol.** Rien ici n'a été fabriqué, pesé ni essayé. Licence des fichiers de conception : CERN-OHL-P-2.0.

English: [README.md](README.md)

## Contenu

| Chemin | Contenu |
|---|---|
| `LOAD_PATH.fr.md` | Cheminement des efforts, de la liaison électrique et de la chaleur dans la cage d'empilement et ses adaptateurs |
| `cad/step/` | Fichiers STEP écrits par CadQuery à partir des définitions paramétriques |
| `drawings/` | Plans SVG cotés avec tableau des trous, en anglais et en français |
| `records/` | Fiches de pièces prêtes pour le catalogue (`gencube.part/1`), à importer par le flux A |
| `UPLOAD_LIST.fr.md` | Cotes de fabricants à téléverser ou à mesurer, par fabricant de structure, fabricant de panneaux et équipement d'exemple |

Les pièces suivent la décision du responsable : une cage d'empilement par bande (quatre tiges M3 aux coordonnées des trous PC/104, un seul pas, une seule orientation), un adaptateur d'extrémité par fabricant de structure, une attache intermédiaire par bande, un plateau d'équipement par famille d'équipements, un jeu d'équerres de panneau par fabricant de panneaux.

Les dimensions et les masses estimées en aluminium 6061-T6 et 7075-T7351 sont dans `docs/hardware/mechanical/PARTS_AND_MASS.fr.md`.

## Paramétrique là où les données de fabricants manquent

Aucun fabricant de structure ou de panneau ne publie son motif de trous sous forme de coordonnées. L'adaptateur d'extrémité, les blocs de l'attache, les plateaux d'équipement et l'équerre de panneau portent donc des motifs provisoires, signalés sur chaque plan et dans chaque fiche. `UPLOAD_LIST.fr.md` indique ce qu'il faut mesurer ou téléverser avant de figer un motif. Les valeurs de fabricants téléversées vont dans le dépôt privé, hors du dépôt public.

Les définitions sont dans `src/gencube/mech/parts.py` ; les motifs sont dans `data/mech/interface_patterns.yaml` et `data/mech/unit_patterns.yaml`.

## Régénérer

```
python -m gencube.mech --lang fr build   # plans, fiches, liste de téléversement, tables, fichiers STEP
python -m gencube.mech --lang fr parts   # dimensions et masses
```

L'export STEP demande CadQuery (`pip install cadquery`). Les plans, les fiches et les tables n'en ont pas besoin.

Ces informations ne sont pas garanties et doivent être vérifiées auprès de l'autorité concernée (contrôle des exportations, fournisseur de lancement, conditions de licence de chaque document de fabricant).
