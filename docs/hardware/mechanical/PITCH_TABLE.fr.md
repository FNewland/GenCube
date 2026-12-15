# Options de pas des cartes

Généré par `python -m gencube.mech build` à partir des fichiers de `data/mech`. Ne pas modifier à la main.

Statut de cette sortie : conception et analyse de matériel ouvert, non construit, non vérifié, pas pour le vol.

| Pas (mm) | Entretoise (mm) | Engagement des broches (mm), catalogue 3,68 à 6,35 | Dépassement du maximum (mm) | Composant le plus haut au-dessus de la carte avec 4 mm dessous (mm) | Hauteurs LibreCube admises | Cartes par 1U | Cartes par 1U avec une carte d'adaptation | Bande libre pour la plaque d'attache (mm) | Carte d'adaptation |
|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| 15 | 13.40 | 8.24 | +1.89 | 9.00 | oui | 6 | 5 | 2.40 | tient dans deux pas (30.00 mm) : engagement dessous 5.84, dessus 5.84 mm, broche de barrette 5.84 mm |
| 15.24 | 13.64 | 8.00 | +1.65 | 9.24 | oui | 6 | 5 | 2.64 | tient dans deux pas (30.48 mm) : engagement dessous 5.84, dessus 5.36 mm, broche de barrette 5.84 mm |
| 16 | 14.40 | 7.24 | +0.89 | 10.00 | oui | 5 | 4 | 3.40 | tient dans deux pas (32.00 mm) : engagement dessous 5.34, dessus 4.34 mm, broche de barrette 5.84 mm |
| 16.84 (15.24 mm spacer) | 15.24 | 6.40 | +0.05 | 10.84 | oui | 5 | 4 | 4.24 | tient dans deux pas (33.68 mm) : engagement dessous 5.95, dessus 4.34 mm, broche de barrette 8.13 mm |

Plage de pas qui garde l'engagement de l'ESQ-126-39 dans la ligne du catalogue : 16.89 à 19.56 mm. Aucune convention en usage n'y entre.

Proposition pour le responsable : 15.0 mm. Le profil enregistre toujours le pas comme non décidé.
