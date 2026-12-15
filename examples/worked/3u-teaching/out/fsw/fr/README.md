# Configuration du logiciel de vol de GenCube worked example: 3U teaching mission

Écrit par gencube.fsw 0.1 à partir de mission.yaml et des fiches d'équipement de ses éléments. Régénérer après toute modification ; ne pas modifier à la main.

- `units.yaml`: liste des équipements avec bus, adresse et origine de l'adresse
- `mode_table.yaml`: équipements sous tension dans chaque mode, pour autant que le fichier de mission le dise
- `fdir_limits.yaml`: squelette de la table des limites ; chaque limite et chaque action restent vides tant que l'équipe ne les a pas fixées
- `housekeeping.yaml`: structures de servitude, leurs paramètres et leurs cadences
- `dictionary.yaml`: identifiants des commandes, télémesures et événements tels que générés
- `pus_mapping.yaml`: service et sous-service PUS-C de chaque commande et rapport, avec la règle (pus_mapping.md)
- `xtce`: base de données sol XTCE 1.2
- `fprime`: composants F Prime, tables, fragment de topologie et bibliothèque GenCube
- `simulators`: un simulateur d'équipement en Python par fiche
- `HOOKS.md`: liste des points d'extension écrits à la main
- `report.yaml`: résultats de validation, fiches manquantes, ce qui a été vérifié ou non

Cette configuration est incomplète : 6 équipement(s) utilisent une fiche synthétique de remplacement à la place de la fiche de l'équipement réel.

Des fiches synthétiques de remplacement sont utilisées pour : eps, mtq, radio, sun, antenna, payload. Elles ne décrivent aucun produit réel et doivent être remplacées par les fiches des équipements réels.

Les composants générés ont besoin d'un pilote de bus pour chaque transport sur l'ordinateur retenu. Sur un ordinateur de bord de fabricant, ces pilotes viennent du fabricant, à ses conditions. Le C++ généré n'a pas été compilé par le générateur.

Avis : les informations sur les conditions des fabricants, les licences et le contrôle des exportations figurant dans cette sortie ne sont pas garanties et doivent être vérifiées auprès du fabricant ou de l'autorité concernée.
