# Format de description des cartes, vérifications et contrôle d'un montage

État des cartes décrites dans ce format : **non fabriquées, non vérifiées, pas pour le vol**. Les vérifications établissent des propriétés d'une description. Elles ne disent rien d'une carte fabriquée tant que celle-ci n'a pas été réalisée selon la description et essayée.

## Le format `gencube.hw.board/1`

Un fichier YAML par carte dans `hardware/electrical/boards/`. Un fichier peut étendre un fichier de base (`extends:`) ; les tables se fusionnent, de sorte qu'une carte remplace une entrée de la base.

| Clé | Sens |
|---|---|
| `id`, `kind`, `blank`, `title` | identité ; `kind` vaut `adapter_blank` ou `bench_motherboard` |
| `status`, `licence` | doivent indiquer `built: false`, `verified: false`, `flight: false` et `CERN-OHL-P-2.0` |
| `profiles`, `provenance` | profils d'épine dorsale servis ; source et confiance, comme dans les fichiers du noyau |
| `design_loads` | courant pour lequel chaque rail est dimensionné, en ampères ; la masse porte la somme |
| `mechanical` | contour et trous (`profile` sur une carte vierge), couches, zone des liaisons, éléments de hauteur avec leur confiance |
| `connectors` | identifiant, `kind` (`stack`, `patch`, `test`, `harness`, `power_in`, `switch`, `bond`), broches et, pour une broche, le réseau auquel elle est reliée en dur |
| `nets` | cuivre nommé : `function` (une fonction de signal du noyau), `inhibit: true` pour un circuit d'interrupteur, nœuds |
| `links` | positions à deux extrémités, `default` (`open` ou `closed`), pièce, `rating_a`, groupe |
| `parts` | les pièces `series` conduisent entre leurs broches (commutateur, résistance de mesure, fusible) ; les pièces `load` ne relient pas de réseaux (résistance, écrêteur, moniteur) |
| `generate` | structures répétées : `core` (traversée d'une carte vierge), `matrix` (champ de liaisons, `series: 2` double chaque position), `slot_core`, `mirror`, `repeat` |
| `states` | ensembles nommés de liaisons fermées employés par les vérifications, par exemple `bussed` sur le banc |
| `hazards` | pour chaque risque de la liste, la manière d'y répondre (`design`, `build_file`, `procedure`, `not_addressed`) et les pièces ou groupes de liaisons concernés |

Un nœud s'écrit `CONNECTEUR.broche`, `PIECE.broche` ou par un nom de réseau. La connectivité se calcule pour tout ensemble de liaisons fermées ; les pièces en série sont toujours tenues pour conductrices, ce qui est le cas le plus défavorable pour l'isolement.

## Vérifications d'une carte

`python -m gencube.hw --lang fr check` les lance pour chaque profil cité par la carte.

| Vérification | Ce qu'elle établit sur la description |
|---|---|
| `status` | l'état et la licence sont indiqués |
| `core_continuity` | carte vierge : chaque broche du noyau du connecteur inférieur est reliée à la même broche du connecteur supérieur et au réseau de sa fonction ; deux fonctions ne partagent pas un réseau |
| `non_core_open` | chaque broche d'empilement hors noyau n'atteint aucune autre broche ni aucune pièce à la livraison (son propre picot de brassage excepté sur le banc) |
| `bench_default_isolated` | banc : de même pour les broches du noyau, à la livraison |
| `slot_isolation` | banc : toutes liaisons ouvertes, aucune broche d'emplacement ne partage un réseau avec un autre emplacement ni avec l'épine dorsale |
| `bench_core_bus` | banc : liaisons d'emplacement fermées, chaque broche du noyau est sur son réseau d'épine dorsale et deux fonctions ne sont pas reliées |
| `no_inhibit_routing` | carte vierge : aucun réseau, connecteur ni pièce d'inhibition n'existe. Banc : toutes liaisons fermées, un circuit d'inhibition n'atteint que son connecteur et ses interrupteurs, et ne touche aucune liaison |
| `power_pin_current` | le nombre de broches par rail multiplié par le courant par broche du profil, limité par toute liaison en série, couvre la charge indiquée ; la masse couvre la somme |
| `single_link_power_short` | chaque liaison ouverte est fermée à son tour, depuis l'état de livraison et depuis chaque état déclaré ; aucune ne relie deux réseaux d'alimentation différents |
| `two_link_rule` | toutes liaisons ouvertes, aucune broche câblable n'est à une seule liaison d'un réseau d'alimentation : elle y est reliée en dur ou en est à deux positions au moins. C'est pourquoi une seule faute ne peut pas court-circuiter deux rails après qu'un montage a câblé une broche |
| `service_lines` | carte vierge : huit lignes au plus, aucune à fonction fixe, toutes flottantes à la livraison |
| `bus_rules` | terminaisons et résistances de tirage hors circuit à la livraison et au choix ; le banc offre le nombre du profil par bus |
| `ground_reference` | banc : une liaison relie le 0 V au châssis ; aucune autre liaison seule ne le fait ; les réseaux de trous des emplacements flottent à la livraison |
| `mechanical` | contour, trous et positions des pastilles d'empilement suivent le profil ; les emplacements du banc tiennent dans le contour sans se chevaucher |
| `link_area` | carte vierge : les positions tiennent dans la surface libre sur une grille simple. La place pour le routage n'est pas évaluée |
| `hazard_coverage` | chaque risque a une réponse et chaque pièce ou groupe cité existe. Un risque dont la réponse est `not_addressed` laisse la vérification ouverte : il est listé, ce n'est pas une conformité, et `hw check` se termine avec le code 2 |

Les essais de `tests/hw/test_boards.py` faussent une description à dessein (broche hors noyau câblée, liaison du noyau ouverte, réseau d'inhibition sur une carte vierge, sélecteur de rail, champ de puissance non doublé, deux emplacements reliés, seconde référence de masse, terminaison posée) et exigent l'échec de la vérification correspondante.

## Vérifier un fichier de montage d'adaptateur

`python -m gencube.hw --lang fr build MONTAGE.yaml [--part PIECE.yaml]`

1. Le champ `blank` du montage désigne la carte. Chaque entrée de `mapping` devient des positions de liaison : rien pour une broche à sa propre position du noyau ; les deux positions `PM` pour un rail amené sur une autre broche ; une ligne de service avec une position `SS` et une position `SM` pour un signal. Une entrée de `blocked_pins` sur une position du noyau retire les liaisons du noyau de cette broche. Une entrée de `harness_breakouts` prend une ligne de service par broche.
2. La liste d'interconnexions obtenue est comparée à la demande, broche par broche : chaque broche supérieure est sur la fonction demandée, sur la broche de harnais demandée, ou ouverte ; le côté épine dorsale est intact.
3. Avec la fiche de la carte visée (catalogue public, dépôt privé, ou `--part`), chaque connexion est comparée au brochage de la pièce : un rail sur une broche de signal, un signal sur une broche d'alimentation, deux rails différents, une plage de tension hors de celle du rail du profil, un courant supérieur à celui du trajet, et toute connexion à une broche que la fiche désigne comme borne d'inhibition sont des erreurs. La carte doit aussi recevoir une alimentation : un montage qui laisse ouvertes toutes les entrées 5 V, 3,3 V ou batterie de la carte est une erreur, et un montage qui laisse ouvertes des broches d'alimentation dont la fiche n'identifie pas le rail (fonction `P_OTHER`) est incomplet, avec ce qu'il faut définir.
4. Chaque liaison ouverte est fermée à son tour dans l'état monté, les broches d'alimentation de la pièce comptant comme réseaux d'alimentation. Un cas qui relie deux réseaux d'alimentation est une erreur. Les cas qui amènent une alimentation sur une ligne de signal sont comptés et signalés.

Code de sortie 0 : aucune erreur et brochage complet. 2 : aucune erreur trouvée, mais brochage absent ou partiel, ou alimentation de la carte non démontrée, donc résultat incomplet. 1 : erreurs ; le montage ne doit pas être réalisé. 3 : le fichier de montage ou la fiche ne peut pas être lu ou ne respecte pas son schéma ; le message nomme les champs.

Exemples dans `examples/hw/` : trois montages corrects et un montage dangereux à dessein.

## Limites

- Le vérificateur lit une description, pas du cuivre. Un routage doit être comparé à la liste d'interconnexions générée, et un adaptateur monté subit l'essai de continuité de la procédure de mise en service.
- Les cordons de brassage du banc sont hors de la liste d'interconnexions. Les limites de courant des emplacements y sont la protection.
- Une fiche de pièce lue par extraction de texte peut être fausse. La vérification d'un montage vaut ce que vaut le brochage qu'on lui donne.
