# Nomenclatures avec pièces candidates

État : **non fabriqué, non vérifié, pas pour le vol**. Aucune pièce ci-dessous n'a été achetée, montée ni essayée. Pour une pièce marquée `confirmée`, les valeurs indiquées ont été lues sur la page du fabricant citée dans le dernier tableau ; une pièce marquée `à confirmer` est une proposition. Copies lisibles par machine : `hardware/electrical/generated/<carte>/<carte>.bom.csv` ; bibliothèque : `hardware/electrical/parts/candidates.yaml`. Pour régénérer : `python -m gencube.hw generate`.

Positions compte les emplacements sur la carte. À acheter vaut zéro pour une position de pont de soudure, qui ne demande aucune pièce.

## `gc-bench-mb`

| Clé de pièce | Positions | À acheter | Fabricant et référence candidate | État |
|---|---|---|---|---|
| `bench_terminal_16` | 1 | 1 | générique | à confirmer |
| `bench_terminal_2` | 3 | 3 | générique | à confirmer |
| `bond_stud_m4` | 1 | 1 | générique | à confirmer |
| `can_split_terminator` | 4 | 4 | générique | à confirmer |
| `current_monitor_3ch` | 6 | 6 | Texas Instruments INA3221 | confirmée |
| `efuse` | 18 | 18 | Texas Instruments TPS25947 | confirmée |
| `esd_can` | 2 | 2 | générique | à confirmer |
| `esd_jack` | 1 | 1 | générique | à confirmer |
| `fuse_holder` | 3 | 3 | générique | à confirmer |
| `harness_6` | 2 | 2 | Harwin Gecko G125 series, 6 way (order code to be chosen) | à confirmer |
| `heavy_link` | 22 | 22 | générique | à confirmer |
| `patch_header` | 8 | 8 | Samtec TSW-1xx-07-L-S | à confirmer |
| `patch_header_4x26` | 6 | 12 | Samtec TSW-126-07-L-D | à confirmer |
| `rc_tie` | 6 | 6 | générique | à confirmer |
| `res_pullup` | 4 | 4 | générique | à confirmer |
| `reverse_block` | 3 | 3 | générique | à confirmer |
| `shunt_jumper` | 120 | 120 | générique | à confirmer |
| `shunt_resistor` | 18 | 18 | générique | à confirmer |
| `stack_socket_tht` | 6 | 12 | Samtec ESQ-126-37-G-D | confirmée |
| `standoff_m3` | 6 | 24 | générique | à confirmer |
| `test_point` | 1 | 1 | générique | à confirmer |
| `toggle_switch` | 3 | 3 | générique | à confirmer |
| `tvs_rail` | 3 | 3 | générique | à confirmer |

## `gc-blank-load`

| Clé de pièce | Positions | À acheter | Fabricant et référence candidate | État |
|---|---|---|---|---|
| `can_split_terminator` | 1 | 1 | générique | à confirmer |
| `harness_6` | 3 | 3 | Harwin Gecko G125 series, 6 way (order code to be chosen) | à confirmer |
| `harness_8` | 1 | 1 | Harwin Gecko G125 series, 8 way (order code to be chosen) | à confirmer |
| `link_power_closed` | 14 | 14 | générique | à confirmer |
| `sj_closed` | 6 | 6 | générique | à confirmer |
| `sj_open` | 1835 | 0 | générique | à confirmer |
| `stack_header_smt` | 1 | 2 | Samtec TSM-126-01-L-DV | à confirmer |
| `stack_socket_smt` | 1 | 2 | Samtec SSM-126-L-DV | à confirmer |

## `gc-blank-power`

| Clé de pièce | Positions | À acheter | Fabricant et référence candidate | État |
|---|---|---|---|---|
| `can_split_terminator` | 1 | 1 | générique | à confirmer |
| `harness_6` | 2 | 2 | Harwin Gecko G125 series, 6 way (order code to be chosen) | à confirmer |
| `harness_power_4` | 2 | 2 | Harwin Gecko G125 series, 4 way (order code to be chosen) | à confirmer |
| `link_power_closed` | 14 | 14 | générique | à confirmer |
| `sj_closed` | 6 | 6 | générique | à confirmer |
| `sj_open` | 887 | 0 | générique | à confirmer |
| `sj_open_wide` | 1808 | 0 | générique | à confirmer |
| `stack_header_smt` | 1 | 2 | Samtec TSM-126-01-L-DV | à confirmer |
| `stack_socket_smt` | 1 | 2 | Samtec SSM-126-L-DV | à confirmer |

## `gc-blank-computer`

| Clé de pièce | Positions | À acheter | Fabricant et référence candidate | État |
|---|---|---|---|---|
| `can_split_terminator` | 1 | 1 | générique | à confirmer |
| `harness_6` | 2 | 2 | Harwin Gecko G125 series, 6 way (order code to be chosen) | à confirmer |
| `harness_8` | 2 | 2 | Harwin Gecko G125 series, 8 way (order code to be chosen) | à confirmer |
| `link_power_closed` | 14 | 14 | générique | à confirmer |
| `sj_closed` | 6 | 6 | générique | à confirmer |
| `sj_open` | 1863 | 0 | générique | à confirmer |
| `stack_header_smt` | 1 | 2 | Samtec TSM-126-01-L-DV | à confirmer |
| `stack_socket_smt` | 1 | 2 | Samtec SSM-126-L-DV | à confirmer |

## Courant, cycles d'accouplement, dégazage et questions ouvertes

| Clé de pièce | Courant (A) | Cycles d'accouplement | Dégazage | Source | Question ouverte |
|---|---|---|---|---|---|
| `bench_terminal_16` | non trouvé | non trouvé | non trouvé | - | Choix de la pièce. |
| `bench_terminal_2` | non trouvé | non trouvé | non trouvé | - | Choix de la pièce. |
| `bond_stud_m4` | non trouvé | non trouvé | non trouvé | - | Choix de la pièce. |
| `can_split_terminator` | non trouvé | non trouvé | non trouvé | - | Puissance des résistances en cas de défaut du bus vers le rail batterie. |
| `current_monitor_3ch` | non trouvé | non trouvé | non trouvé | https://www.ti.com/product/INA3221 | Quatre adresses seulement : les six moniteurs se répartissent sur deux bus de mesure. La description montre une paire par emplacement et laisse la répartition à la saisie du schéma. |
| `efuse` | 5.5 | non trouvé | non trouvé | https://www.ti.com/product/TPS25947 | Boîtier sans broches de 2 mm x 2 mm : assemblage en machine. Variante (verrouillage ou relance automatique) à choisir. Les résistances de réglage de limite et de verrouillage par rail ne sont pas encore dans la liste d'interconnexions. |
| `esd_can` | non trouvé | non trouvé | non trouvé | - | Choix du composant. |
| `esd_jack` | non trouvé | non trouvé | non trouvé | - | Choix du composant. |
| `fuse_holder` | non trouvé | non trouvé | non trouvé | - | Référence et calibre selon l'alimentation du banc. |
| `harness_6` | 2.8 | 1000 | non trouvé | https://www.harwin.com/product-ranges/gecko | Code de commande exact et nombre de contacts ; la gamme est à double rangée, une pièce à 6 voies est donc en 2 x 3. Valeurs de dégazage. |
| `harness_8` | 2.8 | 1000 | non trouvé | https://www.harwin.com/product-ranges/gecko | Code de commande exact. |
| `harness_power_4` | 2.8 | 1000 | non trouvé | https://www.harwin.com/product-ranges/gecko | Si 2 A par contact tiennent avec les quatre contacts chargés ; une famille au pas de 2 mm est la solution de repli. |
| `heavy_link` | 10.0 | non trouvé | non trouvé | - | Choix de la pièce. |
| `link_power_closed` | 2.0 | non trouvé | non trouvé | - | Référence dont le courant nominal indiqué dépasse 2 A à la température du cas chaud ; résistance ajoutée dans le rail. |
| `patch_header` | non trouvé | non trouvé | non trouvé | https://suddendocs.samtec.com/catalog_english/tsw_th.pdf | Nombre de positions par connecteur. |
| `patch_header_4x26` | non trouvé | non trouvé | non trouvé | https://suddendocs.samtec.com/catalog_english/tsw_th.pdf | Toute barrette au pas de 2,54 mm convient. |
| `rc_tie` | non trouvé | non trouvé | non trouvé | - | Valeurs à accorder avec le schéma de masse de la mission. |
| `res_pullup` | non trouvé | non trouvé | non trouvé | - | Valeur selon la capacité du câblage du banc. |
| `reverse_block` | non trouvé | non trouvé | non trouvé | - | Choix du composant ; chute à 3,3 V. |
| `shunt_jumper` | 2.0 | non trouvé | non trouvé | - | Référence de cavalier dont le courant nominal indiqué est de 2 A ou plus. |
| `shunt_resistor` | 5.0 | non trouvé | non trouvé | - | Référence. |
| `sj_closed` | 0.5 | non trouvé | non trouvé | - | Géométrie du pont. |
| `sj_open` | 0.5 | non trouvé | non trouvé | - | Géométrie des pastilles et largeur de piste pour le courant indiqué sous vide ; méthode d'inspection d'environ 1 850 positions. |
| `sj_open_wide` | 2.0 | non trouvé | non trouvé | - | Si environ 2 700 positions de cette taille tiennent sur les deux faces. |
| `stack_header_smt` | 5.6 | non trouvé | non trouvé | https://suddendocs.samtec.com/catalog_english/tsm.pdf | Même question de pas que pour l'embase. Hauteur du corps absente de la page lue. L'option à pions de centrage demande des trous qui ne doivent pas tomber sur une pastille de l'autre face. |
| `stack_socket_smt` | 5.6 | non trouvé | non trouvé | https://suddendocs.samtec.com/catalog_english/ssm_sm.pdf | Pas : H1 et H2 sont deux barrettes à double rangée à 5,08 mm d'entraxe, de sorte que les pattes intérieures des deux barrettes se font face à 2,54 mm. La largeur des pattes du type -DV ne figure pas sur la page du catalogue ; si elles se touchent, le montage en surface est impossible et le sandwich à deux cartes s'applique. Profondeur d'insertion de 4,34 à 7,24 mm : une carte dont les queues dépassent de 10,59 mm doit rester à au moins 3,35 mm au-dessus de l'embase. La hauteur du corps ne figure pas sur la page lue. Aucun ancrage traversant : les tiges et les entretoises portent la charge. |
| `stack_socket_tht` | 5.7 | 100 | non trouvé | https://suddendocs.samtec.com/catalog_english/esq_th.pdf | La profondeur d'insertion du catalogue est de 3,68 à 6,35 mm ; les cartes à queues longues entrent plus loin. L'embase doit être surélevée ou d'un type plus haut si les queues touchent le fond. Soudure à la vague au plomb seulement, selon la fiche du catalogue. |
| `standoff_m3` | non trouvé | non trouvé | non trouvé | - | Hauteur selon l'embase de l'emplacement et la longueur des queues des cartes. |
| `test_point` | non trouvé | non trouvé | non trouvé | - | Choix de la pièce. |
| `toggle_switch` | non trouvé | non trouvé | non trouvé | - | Pouvoir de coupure selon le courant de batterie du système d'alimentation en essai. |
| `tvs_rail` | non trouvé | non trouvé | non trouvé | - | Tension de veille par rail et par classe de batterie. |
