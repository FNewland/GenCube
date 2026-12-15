# Adaptateurs mécaniques et chemins d'efforts (flux E2)

**Statut : conceptions et analyses de matériel ouvert, non construites, non vérifiées, pas pour le vol.** English: [README.md](README.md)

| Document | Contenu |
|---|---|
| [STRUCTURAL_MODEL.fr.md](STRUCTURAL_MODEL.fr.md) | Le modèle structural d'empilement : hypothèses avec leur niveau de confiance, résultats, contrôle fait sur chaque résultat, mesures à faire sur le premier matériel |
| [ENVELOPE_TABLE.fr.md](ENVELOPE_TABLE.fr.md) | Enveloppe d'empilement pré-analysée par bande (générée) |
| [PITCH_DECISION.fr.md](PITCH_DECISION.fr.md) | Pas des cartes : ce qu'implique chaque candidat, et une proposition pour le responsable |
| [PITCH_TABLE.fr.md](PITCH_TABLE.fr.md) | Table des pas (générée) |
| [PARTS_AND_MASS.fr.md](PARTS_AND_MASS.fr.md) | Pièces de référence, dimensions, masses en 6061 et 7075 (générée) |
| `hardware/mechanical/LOAD_PATH.fr.md` | Chemins d'efforts, de liaison électrique et de chaleur |
| `hardware/mechanical/UPLOAD_LIST.fr.md` | Cotes de fabricants à téléverser ou à mesurer |

## Commandes

```
python -m gencube.mech --lang fr check-stack examples/mech/mission_1u_stack.yaml   # empilement d'un MissionProject par rapport à l'enveloppe
python -m gencube.mech --lang fr check-stack --masses 100,120,80,90 --size 1U      # masses des stations en grammes, depuis le bas
python -m gencube.mech --lang fr envelope [--write]   # afficher ou recalculer la table d'enveloppe
python -m gencube.mech --lang fr board                # premier mode de carte selon la masse
python -m gencube.mech --lang fr bolt                 # bilan de précharge, vérifications des tiges et des filets
python -m gencube.mech --lang fr pitch                # table des pas
python -m gencube.mech --lang fr thermal              # attache utilisée comme équerre T1
python -m gencube.mech --lang fr parts                # pièces et masses
python -m gencube.mech --lang fr build                # plans, fiches, liste de téléversement, tables, fichiers STEP
```

`check-stack` renvoie 0 quand l'empilement est dans l'enveloppe et complet, 1 sinon. Pour un fichier de mission, il reprend le plan d'emplacements du configurateur (catalogue public) : pas entre cartes lu dans le profil, 13,6 mm de plus sous chaque carte qui demande un adaptateur (`gencube hw height`) ; sa longueur d'empilement est donc celle du rapport de conception. Les identifiants, les clés et les options restent en anglais.

## Emplacements

Code dans `src/gencube/mech/`, tables dans `data/mech/` (chacune avec une clé `schema:`, une source et un niveau de confiance), tests dans `tests/mech/`, fichiers de conception dans `hardware/mechanical/`.

La vérification d'empilement lit les pièces d'empilement d'un fichier de mission dans l'ordre des positions et prend chaque masse dans la fiche de pièce. Une pièce sans masse enregistrée reçoit 150 g pour le calcul et le résultat est marqué incomplet. `--masses`, donné avec un fichier de mission, fournit des masses de travail pour un empilement, dans l'ordre des positions (`?` garde la valeur de la fiche) ; la sortie les nomme et précise que le résultat ne vaut que pour ces masses. La vérification prend les attaches existantes dans `--tie` ; elle ne lit pas une attache inscrite comme pièce dans le fichier de mission.
