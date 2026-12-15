# Pièces de référence et masses estimées

Généré par `python -m gencube.mech build` à partir des fichiers de `data/mech`. Ne pas modifier à la main.

Statut de cette sortie : conception et analyse de matériel ouvert, non construit, non vérifié, pas pour le vol.

| Pièce | Type | Dimensions (mm) | Masse, 6061-T6 (g) | Masse, 7075-T7351 (g) | Remarques |
|---|---|---|---:|---:|---|
| `gencube.mech.stack-cage.gc-a` | cage d'empilement | 86.01 x 91.73 x 99 | 38.5 | - | Pour 6 cartes ; tiges et écrous en acier, entretoises en 6061-T6 ; cartes non comprises. |
| `gencube.mech.end-adapter.generic-midside-4xm3` | adaptateur d'extrémité | 96.17 x 96.89 x 3 | 45.8 | 47.7 | Motif d'interface provisoire. |
| `gencube.mech.end-adapter.generic-midside-4xm3.tapped` | adaptateur d'extrémité | 96.17 x 96.89 x 3 | 45.9 | 47.8 | Motif d'interface provisoire. |
| `gencube.mech.mid-stack-tie.gc-a` | attache intermédiaire | 97.97 x 96.89 x 8 | 24.0 | 25.0 | Motif d'interface provisoire. |
| `gencube.mech.mid-stack-tie.gc-b-2cell` | attache intermédiaire | 211.12 x 96.89 x 8 | 53.4 | 55.6 | Motif d'interface provisoire. |
| `gencube.mech.unit-tray.gomspace-nanotorque-gsw-600` | plateau d'équipement | 90.17 x 95.89 x 2.5 | 53.0 | 55.1 | Motif d'interface provisoire. Avec gomspace.nanotorque-gsw-600 (180 g), le premier mode est d'au moins 242 Hz. |
| `gencube.mech.unit-tray.aac-hyperion-st200` | plateau d'équipement | 90.17 x 95.89 x 2.5 | 53.0 | 55.1 | Motif d'interface provisoire. Avec aac-hyperion.st200 (42 g), le premier mode est d'au moins 430 Hz. |
| `gencube.mech.unit-tray.gomspace-nanopower-bp4` | plateau d'équipement | 97.97 x 95.89 x 8.5 | 60.7 | 63.2 | Motif d'interface provisoire. Avec gomspace.nanopower-bp4 (270 g), le premier mode est d'au moins 201 Hz. |
| `gencube.mech.panel-bracket.generic-panel-2xm3` | équerre de panneau | 16 x 14 x 16 | 2.3 | 2.4 | Motif d'interface provisoire. |

Les masses viennent du volume paramétrique et d'une masse volumique de manuel. Rien n'a été pesé.
