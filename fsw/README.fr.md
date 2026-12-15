# Logiciel de vol GenCube : le côté F Prime

English: [README.md](README.md)

Ce dossier contient ce qui est écrit à la main et commun à toutes les missions. Les composants d'une mission sont générés et ne sont pas conservés ici.

| Chemin | Contenu |
|---|---|
| `lib/gencube_dm/` | Le cœur du gestionnaire d'équipement piloté par tables : C++11 portable, sans dépendance à F Prime ni à un système d'exploitation. Il construit les requêtes, vérifie et découpe les réponses, découpe les flux d'octets en trames et exécute les schémas de transaction sous la forme d'un automate cadencé par `tick()`. Une table constante par fiche d'équipement remplace un pilote écrit à la main |
| `GenCube/Ports/UnitPorts.fpp` | Ports qu'un composant applicatif utilise pour joindre n'importe quel gestionnaire d'équipement |
| `GenCube/Bus/Bus.fpp` | Interfaces de pilote de bus que F Prime ne fournit pas : bus de paquets (CAN, CSP) et lignes analogiques et discrètes. I2C, SPI, GPIO et flux d'octets utilisent `Drv/Interfaces` de F Prime |
| `generated/` | Emplacement des composants d'une mission ; rien n'y est versionné |

## Une interface de pilote de bus par transport

| Transport | Interface côté gestionnaire d'équipement | Pilote de référence dans la topologie générée |
|---|---|---|
| I2C | `Drv.I2c`, `Drv.I2cWriteRead` | `Drv.LinuxI2cDriver` |
| SPI | `Drv.SpiWriteRead` | `Drv.LinuxSpiDriver` |
| UART, RS-422, RS-485 | ports client de flux d'octets de `Drv/Interfaces/ByteStreamDriver.fpp` | `Drv.PosixUartDriver` |
| CAN, CSP | `GenCube.PacketWriteRead` | `GenCube.PacketBusDriver` (modèle seulement) |
| Lignes analogiques et discrètes | `GenCube.AnalogueRead`, `GenCube.LineWrite`, `GenCube.LineRead` | `GenCube.AnalogueIoDriver` (modèle seulement) |

Les deux pilotes GenCube sont des modèles FPP sans C++. Les écrire relève du travail de carte : un pilote CAN pour l'ordinateur retenu, libcsp derrière `PacketWriteRead` pour les équipements CSP, les pilotes de convertisseur et de temporisateur derrière les ports de ligne.

## Compiler avec une copie de travail de F Prime

Ces étapes n'ont pas été exécutées : aucun déploiement F Prime n'a été construit dans l'espace de travail où ce texte a été écrit. Les modèles FPP ont été vérifiés avec `fpp-check` 4.0.0a2 et la révision de F Prime du 14 décembre 2026, et les déclarations des gestionnaires des squelettes générés ont été comparées aux classes de base écrites par `fpp-to-cpp`.

1. Créer ou ouvrir un projet F Prime (`fprime-bootstrap project`), avec les outils de son `requirements.txt` installés.
2. Générer la mission : `python -m gencube.fsw mission MISSION.yaml -o SORTIE --fprime-root <projet>/lib/fprime`. Avec `--fprime-root`, le FPP généré est vérifié avant la compilation.
3. Copier ou lier `SORTIE/fprime` dans le projet (par exemple sous `GenCubeUnits/`) et ajouter au `project.cmake` du projet :
   ```cmake
   add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/GenCubeUnits/lib/gencube_dm")
   add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/GenCubeUnits/GenCube")
   add_fprime_subdirectory("${CMAKE_CURRENT_LIST_DIR}/GenCubeUnits/Components/<chaque composant>")
   ```
4. Dans la topologie du déploiement, importer la topologie générée (`import <Mission>.<Mission>Units`), relier l'entrée de cycle du groupe de cadence ainsi que les ports de commande, d'événement, de télémesure et de temps de chaque gestionnaire par les connexions de motif habituelles, et remplacer les instances de pilotes de bus de référence par celles de la carte.
5. Écrire les points d'extension listés dans `SORTIE/HOOKS.md`. Chacun est repéré par `HAND-WRITTEN` dans la source du composant.
6. Compiler, puis essayer chaque gestionnaire face à son simulateur Python ou à l'équipement sur banc avant de s'y fier.

Le cœur seul se compile sur un poste avec `cmake -S fsw/lib/gencube_dm -B out && cmake --build out`. `python -m gencube.fsw golden -o DOSSIER --run` le compile avec les tables de chaque fiche publique et le compare à la référence Python.

## Cartes prises en charge par F Prime

D'après la note de recherche GenCube 04, lue sur la page des plateformes de F Prime en novembre 2026 : Linux sur Raspberry Pi et x86 ; VxWorks 7 sur BeagleBone Black et PolarFire SoC ; FreeRTOS sur Feather M4 ; Zephyr sur Pi Pico, Pico 2, PyCubed et Teensy 4.1 ; sans système d'exploitation sur STM32H753. Annoncées : GR712RC, GR740, Vorago, VOXL2, HPSC. Consulter la liste à jour sur https://fprime.jpl.nasa.gov/platforms avant de choisir.

Aucun ordinateur de bord commercial pour CubeSat ne figure dans cette liste. En utiliser un suppose un portage de carte (couche système d'exploitation, chaîne de compilation) et des pilotes de bus. Ceux-ci reposent sur le paquet de support de carte et les pilotes du fabricant, fournis à ses propres conditions et le plus souvent non publiables. GenCube génère les gestionnaires d'équipement au-dessus de l'interface de pilote de bus et rien en dessous. Sur un ordinateur de fabricant dont le micrologiciel de bus est fermé, traiter l'ordinateur comme un équipement placé derrière CSP ou une liaison série.

## Limites du cœur

- Trames de 320 octets au plus, 8 arguments par commande, 48 valeurs par réponse, 96 voies de télémesure par équipement, 8 demandes en file. Les constantes figurent en tête de `gencube_dm.hpp`.
- Les équipements CANopen et les tramages custom autres que NMEA 0183 sont hors du cœur.
- Les conversions par table et les courbes constructeur laissent la valeur brute.
- Les commandes texte écrivent les nombres réels avec neuf chiffres significatifs.

Avis : les informations sur les conditions des fabricants, les licences et le contrôle des exportations figurant dans ce document ne sont pas garanties et doivent être vérifiées auprès du fabricant ou de l'autorité concernée.

Licence : MIT pour le code de ce dossier.
