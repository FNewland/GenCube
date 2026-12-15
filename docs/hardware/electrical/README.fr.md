# Matériel électrique GenCube : documents

État des quatre conceptions : **non fabriquées, non vérifiées, pas pour le vol**. Chacune est une description qu'un programme peut vérifier et qu'un routage doit reproduire. Rien ici n'a été fabriqué ni mesuré. Licence du matériel : CERN-OHL-P-2.0.

| Document | Contenu |
|---|---|
| `bench-motherboard.fr.md` | Exigences et conception de la carte mère de banc d'essai `gc-bench-mb` |
| `adapter-blanks.fr.md` | Exigences et conception des trois cartes vierges d'empilement : partie commune, puis `gc-blank-load`, `gc-blank-power`, `gc-blank-computer` |
| `board-format-and-checks.fr.md` | Le format déclaratif des cartes, les vérifications, et la vérification d'un fichier de montage |
| `bill-of-materials.fr.md` | Pièces candidates par carte, avec état, courant, cycles d'accouplement et dégazage |
| `bring-up-and-safe-to-mate.fr.md` | Mesures avant de poser une carte achetée sur le banc, et séquence de première mise sous tension |
| `kicad-status.fr.md` | Ce qui a été généré pour KiCad, ce que les outils ont rapporté, et ce qui reste à faire |

## Commandes

```
python -m gencube.hw --lang fr check [CARTE] [--profile GC-A]
python -m gencube.hw --lang fr build MONTAGE.yaml [--part PIECE.yaml | --private REP | --public-only]
python -m gencube.hw --lang fr generate [-o REP]
python -m gencube.hw --lang fr height CARTE
python -m gencube.hw --lang fr kicad-check
```

Les identifiants, les clés et les options restent en anglais.

## Décisions du responsable suivies par ces conceptions

- La carte mère de banc et les cartes vierges sont conçues en parallèle.
- Trois cartes vierges : carte de charge, système d'alimentation, ordinateur. Un fichier de montage par carte du catalogue.
- Toute broche hors noyau est ouverte à la livraison.
- Aucune fonction d'inhibition sur un adaptateur. Les broches d'inhibition ne traversent jamais. Les lignes d'inhibition passent par harnais.
- Courant par broche de 2,0 A (hypothèse du profil) tant qu'une carte vierge n'a pas été essayée.
