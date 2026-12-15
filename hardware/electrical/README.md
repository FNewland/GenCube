# GenCube electrical hardware

**Status of every design in this folder: unbuilt, unverified, not for flight.** These are open-hardware designs on paper. Nobody has made, powered or measured a board. A check that passes here is a statement about a description.

Licence: CERN-OHL-P-2.0 (`LICENCE-CERN-OHL-P-2.0.txt`). The hardware is generic. Nothing in this folder describes a commercial board; the mapping to a given board lives in an adapter build file.

| Folder | Content |
|---|---|
| `boards/` | The four board descriptions (`gencube.hw.board/1`): `gc-bench-mb`, `gc-blank-load`, `gc-blank-power`, `gc-blank-computer`, and the common base of the blanks |
| `parts/candidates.yaml` | Candidate parts, each marked `confirmed` (with the maker's page) or `to_be_confirmed` |
| `generated/` | Written by `python -m gencube.hw generate`: KiCad netlist, net and link tables, bill of materials, drawings in English and French, KiCad board file with placement only |
| `generated/KICAD_TOOL_RUN.md` | What the KiCad tools on the build machine reported when they opened the generated files |

Documents: `docs/hardware/electrical/`. Commands:

```
python -m gencube.hw check                      # netlist checks, every board, both profiles
python -m gencube.hw build BUILD.yaml           # apply an adapter build file to its blank and check it
python -m gencube.hw generate                   # rewrite generated/
python -m gencube.hw height gc-blank-load       # stack height taken by a blank
python -m gencube.hw kicad-check                # open the generated boards with KiCad, if installed
```

---

# Matériel électrique GenCube

**État de chaque conception de ce dossier : non fabriquée, non vérifiée, pas pour le vol.** Ce sont des conceptions de matériel libre sur papier. Personne n'a fabriqué, alimenté ni mesuré une carte. Une vérification conforme porte ici sur une description.

Licence : CERN-OHL-P-2.0 (`LICENCE-CERN-OHL-P-2.0.txt`). Le matériel est générique. Rien dans ce dossier ne décrit une carte du commerce ; la correspondance avec une carte donnée se trouve dans un fichier de montage d'adaptateur.

| Dossier | Contenu |
|---|---|
| `boards/` | Les quatre descriptions de cartes (`gencube.hw.board/1`) : `gc-bench-mb`, `gc-blank-load`, `gc-blank-power`, `gc-blank-computer`, et la base commune des cartes vierges |
| `parts/candidates.yaml` | Pièces candidates, chacune marquée `confirmed` (avec la page du fabricant) ou `to_be_confirmed` |
| `generated/` | Écrit par `python -m gencube.hw generate` : liste d'interconnexions KiCad, tables de réseaux et de liaisons, nomenclature, dessins en anglais et en français, fichier de carte KiCad limité au placement |
| `generated/KICAD_TOOL_RUN.md` | Ce que les outils KiCad de la machine ont rapporté en ouvrant les fichiers générés |

Documents : `docs/hardware/electrical/`. Les commandes sont celles de la partie anglaise ci-dessus ; `--lang fr` donne la sortie en français.
