# Génération du logiciel de vol (`gencube.fsw`)

English: [README.md](README.md)

Décision du responsable : F Prime, gestionnaires d'équipement pilotés par tables et générés à partir de fiches YAML, PUS-C à la frontière sol, XTCE pour la base de données sol.

Le protocole de commande et de télémesure d'un équipement est un fichier de données, une fiche `UnitProtocol` (`gencube.protocol/1`, voir `docs/CORE_SCHEMA.fr.md`). À partir de ce fichier, le paquet vérifie la description, l'exécute en Python face à un simulateur et écrit les produits bord et sol. La même fiche alimente chaque produit : le gestionnaire d'équipement, le simulateur et la base sol décrivent donc les mêmes octets.

## Commandes

```
python -m gencube.fsw list                         # fiches d'équipement des deux niveaux
python -m gencube.fsw classes                      # classes génériques d'équipement
python -m gencube.fsw validate [FICHE ...]         # vérifier des fiches (identifiants ou fichiers) ; --strict rend bloquants les manques de classe
python -m gencube.fsw roundtrip [FICHE ...]        # encodeur et décodeur de référence face à un simulateur de la fiche
python -m gencube.fsw simulator FICHE -o DOSSIER   # simulateur Python
python -m gencube.fsw unit FICHE -o DOSSIER        # gestionnaire d'équipement F Prime d'une fiche
python -m gencube.fsw mission MISSION.yaml -o DOSSIER [--bindings FICHIER] [--fprime-root COPIE_DE_F_PRIME]
python -m gencube.fsw golden -o DOSSIER --run      # cœur C++ vérifié par rapport à la référence Python
python -m gencube.fsw import-research              # fiches privées tirées de la note de recherche 09
```

Les options générales se placent en premier : `--lang en|fr`, `--private DOSSIER`, `--public-only`, `--root DOSSIER`.

## Données de `data/protocols/`

| Fichier | Contenu |
|---|---|
| `framings.yaml` | Listes fermées : tramages et leurs paramètres, règles de somme de contrôle, types de champ, familles de protocole A à G avec les bus et tramages admis pour chacune |
| `patterns.yaml` | Liste fermée des schémas de transaction, avec leurs rôles et paramètres |
| `classes/*.yaml` | Interface générique par classe d'équipement : le socle commun à tout équipement, puis système d'alimentation, batterie, radio UHF (deux formes : modem de trames, nœud de réseau), émetteur en bande S ou X, libération d'antenne, magnétocoupleur, roue de réaction, capteur solaire, viseur d'étoiles, magnétomètre, GNSS, contrôle d'attitude intégré, caméra, et propulsion à titre de proposition. Chaque opération et chaque champ de télémesure a un type, une unité et une description en anglais et en français |
| `pus_mapping.yaml` | Règle qui fait correspondre commandes et rapports aux services PUS-C |
| `units/*.yaml` | Fiches publiques : équipements synthétiques (un ou plusieurs par famille de protocole, signalés comme tels) et fiches ouvertes |

Fiches ouvertes du dépôt : `st.lis3mdl` (table de registres lue dans un pilote Zephyr sous licence Apache-2.0), `ublox.ubx-nav-pvt` (trame UBX et message NAV-PVT, d'après un en-tête Zephyr sous licence Apache-2.0), `nmea0183.gga-rmc` (phrases GGA et RMC, d'après la description publique du projet gpsd). Leur niveau de confiance est `second_hand` : les vérifier dans le document du fabricant avant tout usage en vol.

## Décrire un nouvel équipement

Partir de `examples/fsw/new_unit_example.yaml`. Parcourir le document d'interface de l'équipement dans cet ordre.

1. **Identité et classe.** `id` (le même que celui de l'élément du catalogue s'il existe, pour que le générateur de mission trouve la fiche de lui-même), `unit_class`, `family`. Renseigner `provenance` avec le document source et un niveau de confiance.
2. **Transport.** Une entrée par façon de raccorder l'équipement : bus, adresse si elle est fixe, débit. Une entrée peut nommer le choix de la fiche d'options qui la sélectionne (`option: "interface=i2c"`).
3. **Tramage.** Choisir un style dans `framings.yaml` et fixer `checksum` et `endian`. Un tramage absent de la liste est `custom`, avec un nom de point d'extension ; ce point d'extension est du code.
4. **Temporisation.** `min_gap_ms`, `reply_delay_ms`, `timeout_ms`, `retries`, et la commande de chien de garde avec sa période si l'équipement en a un.
5. **Commandes.** Nom, `code` (octets ; gabarit de texte avec des emplacements `{argument}` pour un protocole texte ; `genre:voies`, par exemple `pwm:0,1,2`, pour les lignes analogiques et discrètes), arguments dans l'ordre avec type, unité et conversion, et la réponse s'il y en a une. `reply_len: 0` déclare un acquittement vide.
6. **Télémesures.** Nom, `request`, `reply_len`, champs avec type, `offset` ou `bits`, unité et conversion, et `period_s` pour l'interrogation périodique.
7. **Rattachement à la classe.** Mettre `class_op` sur une commande et `class_field` sur un champ pour les rattacher à l'interface de classe. Les noms d'arguments doivent être ceux de l'opération de classe ; les unités, celles de la classe. `class_interface` rattache les opérations servies par une télémesure (`get_status: status`). Ce qui n'est pas rattaché reste propre à l'équipement.
8. **Schémas.** Ajouter les transactions en plusieurs étapes de la liste fermée, avec leurs rôles. Tout le reste est `custom`, avec un point d'extension.

Remarques par famille : en CSP, le premier octet du code est le port de destination et la suite forme le début de la charge utile ; une lecture de table est une télémesure dont la requête porte l'en-tête de lecture de table du fabricant. En CANopen, le code se compose de l'octet fort de l'index, de l'octet faible de l'index et du sous-index. En UBX, le code est la classe puis l'identifiant. Types de champ : `u8` à `i64`, `u24`, `i24`, `f32`, `f64`, `bool`, `bytes[N]`, `string[N]`, tableaux comme `u16[6]`, champs de bits avec `bits: [premier, dernier]` ; dans les réponses texte, `hex[N]`, `dec`, `float`, `text`.

Ensuite :

```
python -m gencube.fsw --lang fr validate mon.equipement.yaml
python -m gencube.fsw --lang fr roundtrip mon.equipement.yaml
```

`validate` signale des erreurs (la fiche est inutilisable), des avertissements (manques par rapport à l'interface de classe) et des notes (points d'extension qui seront écrits à la main). `roundtrip` construit un simulateur à partir de la fiche et le pilote avec l'encodeur et le décodeur de référence : chaque champ de télémesure, chaque commande, chaque schéma et trois cas de panne. Cela prouve que la fiche est cohérente avec elle-même. Cela ne prouve pas qu'elle correspond au matériel : il faut pour cela un essai sur banc avec l'équipement.

Une fiche tirée d'un document de fabricant, ou d'un code dont le fabricant détient les droits, va dans le magasin privé (`<magasin privé>/protocols/<id>.yaml`), jamais dans le dépôt. Les générateurs refusent d'écrire dans le dépôt une sortie issue d'une fiche privée.

## Ce qui est généré

`python -m gencube.fsw mission MISSION.yaml -o SORTIE` écrit :

| Sortie | Contenu |
|---|---|
| `units.yaml` | Équipements de la mission, leur fiche, leur bus, l'instance de bus et l'adresse, avec l'origine de l'adresse (rattachements, fiche d'élément ou fiche d'équipement) |
| `mode_table.yaml` | Équipements sous tension ou non dans chaque mode. Tiré de la puissance par mode de la mission ; `null` quand le fichier de mission ne le dit pas |
| `fdir_limits.yaml` | Squelette de la table des limites : une ligne par équipement pour le silence, une par tension, courant, température ou vitesse rattachés à la classe. Limites, compteurs et actions sont vides ; l'équipe les renseigne |
| `housekeeping.yaml` | Une structure de servitude par télémesure : identifiant, période, paramètres avec type brut, unité et étalonnage |
| `dictionary.yaml` | Codes d'opération des commandes, identifiants de télémesure et d'événement tels que générés |
| `pus_mapping.yaml`, `pus_mapping.md` | Service et sous-service de chaque commande et rapport, avec la règle |
| `xtce/<mission>.xtce.xml` | Base XTCE 1.2 : paramètres avec étalonnages, conteneurs de servitude, commandes |
| `fprime/Components/<Équipement>Manager/` | Composant FPP, squelette C++, tables constantes pour le cœur, fichier CMake |
| `fprime/Top/units.fpp` | Instances, instances de pilotes de bus et connexions |
| `fprime/GenCube/`, `fprime/lib/gencube_dm/` | Copie de la bibliothèque écrite à la main dont les composants ont besoin |
| `simulators/` | Un simulateur Python par fiche d'équipement |
| `HOOKS.md` | Chaque endroit où du code doit être écrit à la main |
| `report.yaml`, `README.md` | Résultats de validation, équipements sans fiche et documents à téléverser, vérifications faites |

Un fichier de rattachement (`examples/fsw/bindings_demo_3u.yaml`) apporte ce que les fiches d'élément ne donnent pas : la fiche d'équipement d'un élément, son instance de bus et son adresse, et les équipements qui ne sont pas des éléments du catalogue (un capteur sur une carte sur mesure). Un élément sans fiche d'équipement figure dans le rapport avec le document du fabricant à téléverser, et la conception est marquée incomplète. Rien n'est inventé à sa place. Un équipement rattaché à une fiche synthétique de remplacement (`stand_in: true`) est généré, figure sous `stand_ins` dans `report.yaml`, et laisse lui aussi la configuration marquée incomplète : une fiche de remplacement ne décrit aucun équipement réel.

### Règle de correspondance PUS-C

Chaque télémesure forme une structure de servitude : TM[3,25], activée, désactivée ou demandée une fois par TC[3,5], TC[3,6] et TC[3,27]. Une commande ayant un effet est une fonction, TC[8,1], d'identifiant `numéro d'équipement * 256 + numéro de commande`. Une commande qui règle une valeur mémorisée est aussi un paramètre, TC[20,3]. Une demande de valeurs est un rapport unique de la structure qui les contient. L'accès brut passe par le service d'accès aux équipements, TC[2,7], TC[2,8] et TM[2,9]. Une transaction en plusieurs étapes est une seule fonction. Les demandes sont acquittées par le service 1 ; les événements du gestionnaire d'équipement sont des rapports du service 5 ; les limites FDIR sont des définitions de surveillance du service 12.

Ces numéros ont été écrits de mémoire à partir de l'ECSS-E-ST-70-41C et n'ont pas été relus dans la norme. `pus_mapping.yaml` porte le niveau de confiance `assumed` tant que chaque ligne n'a pas été vérifiée. La disposition des en-têtes secondaires PUS dans le fichier XTCE (champ de temps de 7 octets, identifiants sur 16 bits) est elle aussi une hypothèse. La question de savoir si les paquets PUS-C sont construits à bord ou traduits au sol reste ouverte pour la revue d'architecture.

## Ce qui reste écrit à la main

- **Schémas custom** : automates de modes et séquences hors de la liste fermée (ordre des modes d'estimation et de contrôle d'un système de contrôle d'attitude, veille puis poussée d'un propulseur). Le composant a une branche par point d'extension dans `on_custom()`.
- **Transferts en bloc** : images, fichiers et micrologiciels. Aucun protocole de transfert n'est commun à deux fabricants.
- **Courbes constructeur** : conversions à constantes par numéro de série. La valeur reste brute tant que la courbe n'est pas écrite.
- **Conversions vers la classe** : quand l'équipement fournit une autre grandeur que celle demandée par la classe (position géodésique pour un champ de classe en repère terrestre, tensions de quadrants pour des angles solaires).
- **Tramages custom** : tout tramage hors de la liste fermée, sauf NMEA 0183, fourni avec le logiciel.
- **Équipements CANopen** : la référence Python exécute les transferts SDO accélérés ; le cœur C++ n'a pas de pile de dictionnaire d'objets.
- **Accès brut** et arguments de type chaîne d'octets dans le squelette F Prime.
- **Pilotes de bus** de l'ordinateur retenu, et tout ce qu'un ordinateur de bord de fabricant exige de son fabricant.
- **Limites et actions** de la table FDIR, et les choix marche/arrêt que le fichier de mission laisse ouverts.

`HOOKS.md`, dans la sortie, en donne la liste par équipement.

## Ce qui a été vérifié, et ce qui ne l'a pas été

| Vérification | État |
|---|---|
| Aller-retour de chaque fiche publique à travers son simulateur généré | Exécuté dans les tests (16 fiches) |
| Propriétés des tramages et des sommes de contrôle (aller-retour, découpage de flux, resynchronisation, un bit inversé) | Exécuté dans les tests avec `hypothesis` ; valeurs de contrôle normalisées pour chaque CRC |
| Validateur : chaque genre d'erreur de la liste de test est détecté, avec des messages dans les deux langues | Exécuté dans les tests |
| XTCE par rapport au schéma XTCE 1.2 | Exécuté quand le fichier de schéma est présent sur la machine (`GENCUBE_XTCE_XSD` ou `~/.gencube/cache/xtce/SpaceSystemV1.2.xsd`, avec `xml.xsd` à côté). Le schéma n'est pas livré dans le dépôt. Les tests de structure s'exécutent toujours |
| FPP généré avec `fpp-check` | Exécuté quand `fpp-check` et une copie de travail de F Prime (`FPRIME_ROOT`) sont présents. Réussi avec FPP 4.0.0a2 et la révision de F Prime du 14 décembre 2026 |
| Déclarations des gestionnaires dans les squelettes C++ | Comparées aux classes de base écrites par `fpp-to-cpp`, dans les mêmes conditions |
| Cœur C++ (`fsw/lib/gencube_dm`) | Compilé avec g++ et comparé à la référence Python : trames de requête, décodage des réponses et transcription sur le bus de chaque schéma, pour 16 fiches |
| Squelettes C++ F Prime générés | **Non compilés.** Aucun déploiement F Prime n'a été construit. Prévoir de corriger des erreurs de compilation au premier usage |
| Équipement réel | **Non testé.** Aucun matériel n'a été utilisé |

## Familles d'équipements sans jeu de commandes public

Pour ces familles, aucun jeu de commandes n'a été trouvé dans un document public ou un pilote ouvert (note de recherche 09, section 8.3). GenCube peut conserver pour elles une fiche vide, valide au regard du schéma, et une coquille de pilote. Le détenteur du document d'interface remplit la fiche dans le magasin privé ; la publier exige l'accord écrit du fabricant.

- Contrôle d'attitude intégré : CubeSpace Gen 2 (CubeADCS, CubeWheel, CubeSense, CubeStar), Blue Canyon XACT, AAC Hyperion iADCS, Tensor Tech
- Roues, viseurs d'étoiles et capteurs : AAC Hyperion RW et ST, roues et capteurs NewSpace Systems, SkyFox piNAV, AAC Hyperion GNSS200 (au-delà de sa sortie NMEA)
- Alimentation : AAC Clyde Space Starbuck-Nano, systèmes d'alimentation EnduroSat actuels
- Radios : équipements EnduroSat actuels en bande S et X, Syrlinks (documents sur demande ; le style de trame est connu par un gestionnaire ouvert), Satlab SRS-4, IQ Spacecom XLink, ISISPACE TXS (forme de l'API seulement), GomSpace AX2150, radio UHF NanoAvionics
- Propulsion : Enpulsion, ThrustMe, Dawn Aerospace, GomSpace NanoProp, propulsion NanoAvionics
- Caméras et charges utiles : Simera Sense, Dragonfly Aerospace, AAC Hyperion IM200, GomSpace NanoCam

Les équipements dont le jeu de commandes n'est connu que par le pilote ouvert d'un client ou par un document de fabricant (ISISPACE AntS, iMTQ, TRXVU et iEPS, GomSpace P31u, BPX et AX100, Clyde Space 3G EPS, EnduroSat EPS I, CubeSpace Gen 1, roues et viseur d'étoiles Rocket Lab, arcsec Sagitta, SolarMEMS nanoSSOC-D60, CPUT STX, NanoAvionics EPS) sont importés en fiches privées par `import-research`. Ces fiches ne contiennent que des noms et des codes de commande, au niveau de confiance `extracted` ou `second_hand` ; les formats d'arguments, les réponses et les temporisations restent à renseigner à partir des documents.

Avis : les informations sur les conditions des fabricants, les licences et le contrôle des exportations figurant dans ce document ne sont pas garanties et doivent être vérifiées auprès du fabricant ou de l'autorité concernée.
