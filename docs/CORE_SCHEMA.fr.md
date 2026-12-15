# Schéma du noyau GenCube

Ce document est la référence de tous les types de fichiers du noyau GenCube (`gencube.core`). Les tableaux sont
écrits à partir des modèles par `tools/gen_schema_doc.py` ; modifiez les modèles, `docs/fields.fr.yaml` ou
`docs/schema_text.yaml`, puis lancez l'outil.

Règles valables pour tous les fichiers :

- Un fichier est en YAML et commence par `schema: gencube.<type>/<version>`. Cette clé sélectionne le modèle. Les
  schémas JSON de tous les types se trouvent dans `schemas/` (`gencube schema export` les réécrit).
- Une clé inconnue est une erreur, de même qu'une clé écrite deux fois.
- Les clés, les identifiants et les mots de vocabulaire restent en anglais. Un texte affiché aux utilisateurs
  s'écrit en une chaîne, ou en une chaîne par langue : `{en: "...", fr: "..."}`.
- Un tableau indexé par un nom (broches, connecteurs, ports, options, commandes) est une table de correspondance.
  Le magasin privé peut ainsi ajouter ou remplacer une seule entrée d'une fiche publique.
- « Inconnu » est un état valide. Omettez une valeur, ou écrivez `null`, quand la source ne la donne pas.

Les identifiants de fiche sont en minuscules, avec chiffres, points et traits d'union (`fabricant.modele-variante`).
Le fichier d'une fiche s'appelle `<id>.yaml` dans `catalogue/parts/`, `catalogue/protocols/`, `catalogue/adapters/`,
`data/profiles/` ou `data/payload_contracts/`, et dans `parts/`, `protocols/`, `adapters/` du magasin privé.

## Valeurs avec provenance

Toute valeur enregistrée peut porter son unité, sa source, une confiance et un niveau. Une valeur s'écrit nue
(`mass: 100`) ou sous forme de table. Une valeur nue, comme tout champ laissé vide dans une table, prend la
`provenance` par défaut de sa fiche. Une plage s'écrit `[min, max]` ou sous forme de table.

Mots de confiance : `confirmed` (lu dans la source par une personne, ou vérifié par rapport à elle), `extracted`
(lu par extraction de texte, pas encore vérifié), `second_hand` (rapporté par un tiers autre que le fabricant),
`derived` (calculé à partir de valeurs enregistrées), `assumed` (hypothèse de travail déclarée), `unknown`.

Le niveau ne s'écrit jamais dans un fichier du dépôt. Le chargeur le fixe : `public` pour les valeurs du dépôt,
`private` pour celles du magasin privé. Un fichier du dépôt qui marque une valeur `private` est refusé.

Une valeur peut désigner une valeur d'un autre fichier : `{ref: "kind:id#chemin.pointé"}`, où kind vaut `part`,
`protocol`, `adapter`, `profile` ou `contract`. Le chargeur copie la valeur visée avec sa source et sa confiance,
garde la référence dans `ref`, et écrit la référence (et non la copie) à l'enregistrement du fichier. Une
référence à une valeur privée donne une valeur privée. Les boucles et les références mortes sont des erreurs.

#### `Source`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `title` | texte | oui | Titre du document, du dépôt ou de la page. |
| `rev` | texte | non | Révision, édition ou date du document. |
| `url` | texte | non | Adresse où le document a été trouvé. |
| `page` | texte \| entier | non | Page, tableau ou section où se trouve la valeur. |
| `licence` | texte | non | Licence de la source, si elle en indique une. |
| `note` | texte | non | Ce qu'un lecteur doit savoir sur cette source. |

#### `Provenance`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `source` | Source | non | Document source. Hérite de la valeur par défaut de la fiche s'il est absent. |
| `confidence` | Confidence | non | Niveau de confiance. Hérite de la valeur par défaut de la fiche s'il est absent. |
| `tier` | Tier | non | public ou private. Fixé par le chargeur selon le magasin d'où vient la valeur. |
| `note` | texte | non | Remarque libre sur cette valeur. |

#### `Value`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `value` | scalaire \| liste de scalaire | non | La valeur. null signifie inconnue. |
| `unit` | texte | non | Unité de mesure (symbole SI, ou g, mm, degC, W, V, A, ohm). |
| `ref` | texte | non | Référence à une valeur d'un autre fichier, sous la forme kind:id#chemin.pointé. Le chargeur remplit la valeur. |

#### `Range`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `min` | nombre | non | Limite basse. null signifie inconnue. |
| `max` | nombre | non | Limite haute. null signifie inconnue. |
| `unit` | texte | non | Unité des deux limites. |
| `ref` | texte | non | Référence à une plage d'un autre fichier, sous la forme kind:id#chemin.pointé. |

### Exemple commenté

Trois façons d'écrire une valeur, et une référence.

```yaml
mass: 100                                   # bare: record default provenance
mass: {value: 100, unit: g, confidence: confirmed,
       source: {title: "Unit datasheet", rev: "3.2", page: 14}}
voltage: [6.0, 8.4]                         # a range
current_max: {ref: "profile:GC-A#electrical.pin_current_max"}
```

## PartRecord (fiche de pièce)

Une pièce du catalogue : carte, équipement, adaptateur ou pièce mécanique. Les phases suivantes lisent dans cette
fiche tout ce dont elles ont besoin sur une pièce.

- `stack.pins` contient le brochage H1/H2. Chaque broche a une `function` prise dans la liste contrôlée et le
  `vendor_name` exactement tel que l'écrit la source. Une broche que la source ne mentionne pas est omise ; une
  broche que la source déclare non connectée vaut `NC`.
- `options` est la fiche d'options. Chaque choix porte un `patch` : une fiche partielle fusionnée sur la fiche
  quand le choix est pris (`null` supprime une clé). `apply_options(part, {option: choix})` renvoie la pièce
  telle que commandée. Une option sans choix retenu et sans valeur par défaut n'est pas appliquée.
- `ports` rattache chaque interface fonctionnelle à l'une des dix classes de port de `data/port_classes.yaml`.
- `buses` énumère les bus de données. Pour l'I2C et le CAN de l'empilement, `instance` (A ou B), `address` ou
  `node_id`, `pullups` et `termination` alimentent le contrôle d'empilement.
- `completeness` donne, pour chacun des sept groupes de données, un état et la liste de ce qu'il faut téléverser,
  avec le document du fabricant qui le contient. Voir `DATA_TIERS.fr.md`.
- Un adaptateur mécanique (adaptateur d'extrémité, liaison de mi-empilement, plateau d'équipement, équerre de
  panneau) est une pièce de catégorie `mechanical_adapter` ; `mechanical.adapter_kind` et `mechanical.joins`
  indiquent les motifs d'interface qu'il relie.
- `export_control.status` vaut `none_known`, `permit_required`, `controlled` ou `unknown`. Pour une pièce
  contrôlée, seules les valeurs publiées par le fabricant sont enregistrées.

### `gencube.part/1`

#### `PartRecord`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.part/1` | non | Nom et version du schéma. |
| `id` | texte | oui | Identifiant unique de la pièce (et de sa variante) dans le catalogue. |
| `identity` | Identity | oui | Fabricant, modèle, variante, révision. |
| `category` | Category | oui | Catégorie de la pièce, prise dans la liste fermée. |
| `summary` | texte \| table de texte vers texte | non | Une ligne qui dit ce qu'est la pièce. |
| `open_hardware` | vrai/faux | non | Vrai si les fichiers de conception sont publiés sous licence ouverte. |
| `licence` | texte | non | Licence de la conception, pour le matériel ouvert. |
| `provenance` | Provenance | non | Source, confiance et niveau par défaut de toutes les valeurs de la fiche. |
| `options` | table de texte vers Option | non | Fiche d'options. |
| `stack` | StackConnector | non | Connecteur d'empilement et son brochage. |
| `connectors` | table de texte vers Connector | non | Autres connecteurs, par repère. |
| `ports` | table de texte vers Port | non | Ports fonctionnels par nom, chacun avec sa classe de port. |
| `power` | Power | non | Alimentations, sorties et consommations par mode. |
| `buses` | liste de Bus | non | Bus de données avec adresses et réglages. |
| `mechanical` | Mechanical | non | Contour, trous, masse, hauteurs. |
| `thermal` | Thermal | non | Plages de température, dissipation et classe thermique. |
| `grounding` | Grounding | non | Classe de mise à la masse et liaison des trous. |
| `inhibits` | liste de Inhibit | non | Câblage des interrupteurs. |
| `protocol` | texte | non | Identifiant du UnitProtocol qui décrit le jeu de commandes. |
| `export_control` | ExportControl | non | Statut au regard du contrôle des exportations et son fondement. |
| `heritage` | Heritage | non | Antécédents de vol. |
| `commercial` | Commercial | non | Prix et délai de livraison. |
| `completeness` | Completeness | non | État de chaque groupe de données et éléments à téléverser. |
| `notes` | liste de texte | non | Remarques qui n'ont pas leur place ailleurs. |

#### `Identity`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `vendor` | texte | oui | Nom du fabricant ou du projet. |
| `model` | texte | oui | Nom du produit tel que l'écrit le fabricant. |
| `variant` | texte | non | Variante commandée qui change l'interface. |
| `revision` | texte | non | Révision matérielle décrite par la fiche. |
| `url` | texte | non | Page du produit ou du dépôt. |

#### `Option`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `description` | texte \| table de texte vers texte | non | Ce que l'option sélectionne. |
| `choices` | table de texte vers OptionChoice | oui | Choix, par nom. |
| `default` | texte | non | Choix retenu quand une conception n'en nomme aucun. null si la source ne donne pas de valeur par défaut. |

#### `OptionChoice`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `description` | texte \| table de texte vers texte | non | Ce que ce choix change à la commande. |
| `patch` | table de texte vers quelconque | non | Fiche partielle fusionnée sur la fiche quand le choix est pris ; null supprime une clé. |

#### `StackConnector`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `type` | `PC104-H1H2` \| `none` \| `other` \| `unknown` | non | PC104-H1H2 pour le connecteur d'empilement CubeSat à 2 x 52 broches ; none si la pièce n'a pas de connecteur d'empilement. |
| `part_number` | texte | non | Référence du connecteur monté. |
| `stack_through` | vrai/faux | non | Vrai si les broches traversent vers la carte du dessous. |
| `height_mm` | Value | non | Hauteur du corps du connecteur au-dessus de la carte. |
| `pins` | table de texte vers PinAssignment | non | Brochage indexé par H1-1 .. H2-52. Les broches absentes ne sont pas indiquées par la source. |

#### `PinAssignment`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `function` | SignalFunction | oui | Rôle de la broche, pris dans la liste contrôlée. |
| `vendor_name` | texte | non | Nom du signal exactement comme l'écrit la source. |
| `direction` | Direction | non | Vu de la carte ; out sur une broche d'alimentation signifie que la carte alimente le rail. |
| `level` | texte | non | Niveau logique ou d'alimentation tel que l'indique la source (3V3, 5V, VBAT...). |
| `voltage` | Range | non | Plage de tension sur la broche, en volts. |
| `current_limit` | Value | non | Courant le plus élevé que la broche ou sa voie peut porter, en ampères. |
| `fitting` | Fitting | non | fixed, ou optional si la connexion dépend d'une option de commande ou d'un cavalier. |
| `option` | texte | non | Nom de l'entrée de la fiche d'options qui commande cette broche. |
| `channel` | texte | non | Repère de voie ou d'instance de bus (sortie commutée 3, UART 1). |

#### `Connector`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `function` | texte | non | Usage du connecteur. |
| `type` | texte | non | Famille du connecteur et nombre de broches. |
| `part_number` | texte | non | Référence sur l'équipement. |
| `mate` | texte | non | Référence de la contrepartie. |
| `pins` | table de texte vers PinAssignment | non | Brochage indexé par le numéro de broche ou la couleur de fil qu'emploie la source. |
| `note` | texte | non | Remarque, par exemple un brochage que la source ne donne qu'en texte. |

#### `Port`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `port_class` | PortClass | oui | L'une des dix classes de port de data/port_classes.yaml. |
| `connector` | texte | non | Clé du connecteur dans connectors, ou stack. |
| `description` | texte | non | Ce à quoi le port se raccorde. |
| `front_end` | texte | non | Pour la classe P5 : sortie en courant ou en tension. |

#### `Power`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `supplies` | liste de Supply | non | Alimentations dont la pièce a besoin. |
| `outputs` | liste de Output | non | Alimentations que la pièce fournit. |
| `loads` | table de texte vers Value | non | Puissance consommée par nom de mode, en watts. |

#### `Supply`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | texte | oui | Nom de l'alimentation tel que l'écrit la source. |
| `rail` | SignalFunction | non | Rail de l'épine dorsale qui l'alimente normalement, s'il est connu. |
| `voltage` | Range | non | Plage d'entrée admise, en volts. |
| `current_max` | Value | non | Courant d'entrée le plus élevé, en ampères. |
| `connector` | texte | non | Clé du connecteur, ou stack. |

#### `Output`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | texte | oui | Nom de la sortie tel que l'écrit la source. |
| `rail` | SignalFunction | non | Rail de l'épine dorsale qu'elle alimente, le cas échéant. |
| `voltage` | Range | non | Plage de tension de sortie, en volts. |
| `current_limit` | Value | non | Limite de courant ou seuil de déclenchement, en ampères. |
| `switched` | vrai/faux | non | Vrai si la sortie peut être commandée en marche et à l'arrêt. |
| `channels` | entier | non | Nombre de voies identiques que représente cette entrée. |

#### `Bus`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `type` | BusType | oui | Type de bus. |
| `instance` | `A` \| `B` | non | Instance de bus de l'épine dorsale pour l'I2C et le CAN de l'empilement. |
| `connector` | texte | non | Clé du connecteur, ou stack. |
| `address` | Value | non | Adresse I2C (7 bits), sous forme de nombre. |
| `node_id` | Value | non | Identifiant de nœud CAN ou CSP. |
| `bitrate` | Value | non | Débit en bit/s. |
| `settings` | texte | non | Réglages UART, par exemple 115200 8N1. |
| `pullups` | Fitted | non | Jeu de résistances de tirage I2C sur cette carte. |
| `pullup_ohm` | Value | non | Valeur des résistances de tirage. |
| `termination` | Fitted | non | Terminaison CAN ou RS-4xx sur cette carte. |
| `protocol` | texte | non | Nom du protocole de couche supérieure tel que l'indique la source (CSP, NSP...). |
| `note` | texte | non | Remarque. |

#### `Mechanical`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `size_mm` | Value | non | Contour [x, y, z] en millimètres. |
| `hole_pattern` | texte | non | Identifiant du motif de trous de fixation (pc104 pour le motif d'empilement à quatre trous). |
| `mounting` | texte | non | Mode de fixation d'un équipement qui n'est pas une carte d'empilement. |
| `mass` | Value | non | Masse en grammes. |
| `height_above_mm` | Value | non | Composant le plus haut au-dessus de la carte. |
| `height_below_mm` | Value | non | Composant le plus haut sous la carte. |
| `cog_mm` | Value | non | Centre de gravité [x, y, z], si le fabricant le donne. |
| `drawing` | texte | non | Nom du plan ou du fichier CAO qui contient le contour. |
| `adapter_kind` | MechanicalAdapterKind | non | Pour la catégorie mechanical_adapter : lequel des quatre types d'adaptateur. |
| `joins` | liste de texte | non | Pour la catégorie mechanical_adapter : identifiants des motifs d'interface reliés. |

#### `Thermal`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `operating` | Range | non | Plage de température en fonctionnement, en degC. |
| `survival` | Range | non | Plage de température hors fonctionnement, en degC. |
| `dissipation` | table de texte vers Value | non | Chaleur dissipée par nom de mode, en watts. |
| `thermal_class` | ThermalClass | non | Classe d'interface thermique, de T0 à T4. |

#### `Grounding`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `grounding_class` | GroundingClass | non | Classe de mise à la masse de la pièce. |
| `mounting_holes` | MountingHoleTie | non | Détails de la liaison des trous de fixation. |
| `note` | texte | non | Remarque. |

#### `MountingHoleTie`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `tie` | texte | non | Liaison des trous de fixation au 0 V, dans les termes du fabricant. |
| `resistance_ohm` | nombre | non | Résistance entre les trous et le 0 V. |
| `capacitance_nf` | nombre | non | Capacité entre les trous et le 0 V. |
| `option` | texte | non | Option de commande qui change la liaison. |

#### `Inhibit`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `kind` | InhibitKind | oui | De quel interrupteur il s'agit. |
| `wiring` | texte \| table de texte vers texte | non | Ce que l'interrupteur coupe ou ferme. |
| `connector` | texte | non | Clé du connecteur, ou stack. |
| `pins` | liste de texte | non | Broches auxquelles l'interrupteur se raccorde. |

#### `ExportControl`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `status` | ExportStatus | non | Statut au regard du contrôle des exportations, pour autant qu'il soit connu. |
| `basis` | texte | non | Règlement, rubrique de liste ou déclaration du fabricant sur lesquels repose le statut. |

#### `Heritage`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `trl` | Value | non | Niveau de maturité technologique indiqué par le fabricant. |
| `missions` | liste de texte | non | Missions sur lesquelles la pièce a volé, selon les sources. |
| `note` | texte | non | Remarque. |

#### `Commercial`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `price` | Value | non | Prix catalogue, avec sa devise comme unité. |
| `lead_time_weeks` | Value | non | Délai de livraison en semaines. |
| `url` | texte | non | Adresse où le prix a été lu. |

#### `Completeness`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `pins` | GroupStatus | non | Brochages des connecteurs. |
| `electrical_limits` | GroupStatus | non | Plages de tension et limites de courant. |
| `grounding` | GroupStatus | non | Classe de mise à la masse et liaison des trous de fixation. |
| `command_set` | GroupStatus | non | Protocole de commande et de télémesure. |
| `mechanical_drawing` | GroupStatus | non | Contour, trous et hauteurs des composants. |
| `thermal_limits` | GroupStatus | non | Plages de température et dissipation. |
| `inhibits` | GroupStatus | non | Câblage des interrupteurs. |

#### `GroupStatus`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `status` | GroupState | oui | complete, partial, missing ou not_applicable. |
| `needs_upload` | liste de UploadItem | non | Ce qu'il faut téléverser, et le document qui le contient. |

#### `UploadItem`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `item` | texte | oui | Ce qui manque, sous forme de clé ou de courte expression (brochage d'empilement, adresse I2C). |
| `vendor_document` | texte | non | Titre du document du fabricant qui le contient. |
| `how_to_obtain` | HowToObtain | non | Moyen pour un utilisateur d'obtenir ce document. |
| `note` | texte \| table de texte vers texte | non | Remarque à l'intention de l'utilisateur. |

### Exemple commenté

Une carte d'alimentation fictive avec une option. Pour une pièce commerciale, le brochage montré ici serait rangé dans le magasin privé.

```yaml
schema: gencube.part/1
id: example.power-board
identity: {vendor: Example, model: Power Board, revision: B}
category: eps
provenance:
  source: {title: "Power Board ICD", rev: "B"}
  confidence: confirmed
options:
  i2c_pullups:
    description: {en: "I2C pull-ups fitted or not", fr: "Résistances de tirage I2C montées ou non"}
    default: fitted
    choices:
      fitted: {}
      removed: {patch: {buses: [{type: i2c, instance: A, connector: stack, address: 0x2B, pullups: not_fitted}]}}
stack:
  type: PC104-H1H2
  pins:
    H1-41: {function: I2C_A_SDA, vendor_name: SDA, direction: bidir, fitting: fixed}
    H1-43: {function: I2C_A_SCL, vendor_name: SCL, direction: bidir, fitting: fixed}
    H1-47: {function: SW_OUT, vendor_name: OUT1, direction: out, current_limit: {value: 2.0, unit: A}, channel: "1"}
    H2-29: {function: GND, vendor_name: GND}
    H2-45: {function: VBAT, vendor_name: VBAT, direction: out, voltage: [6.0, 8.4]}
connectors:
  J3: {function: "flight preparation", type: "6-pin wire-to-board", pins: {"1": {function: GND}, "2": {function: INH_RBF, vendor_name: RBF}}}
ports:
  stack: {port_class: P7, connector: stack}
power:
  outputs: [{name: OUT1, voltage: [4.9, 5.1], current_limit: 2.0, switched: true}]
  loads: {idle: {value: 0.15, unit: W}}
buses:
  - {type: i2c, instance: A, connector: stack, address: 0x2B, pullups: fitted}
mechanical: {hole_pattern: pc104, mass: {value: 100, unit: g}}
thermal: {operating: [-40, 85], thermal_class: T0}
grounding: {grounding_class: rc_tied, mounting_holes: {tie: "1 Mohm in parallel with 10 nF"}}
inhibits:
  - {kind: rbf, wiring: {en: "opens the battery positive line", fr: "ouvre la ligne positive de la batterie"}, connector: J3, pins: ["2"]}
export_control: {status: none_known}
completeness:
  pins: {status: complete}
  electrical_limits: {status: partial, needs_upload: [{item: electrical_limits, vendor_document: "Power Board ICD", how_to_obtain: vendor_request}]}
  grounding: {status: complete}
  command_set: {status: missing, needs_upload: [{item: command_set, vendor_document: "Power Board software manual", how_to_obtain: nda}]}
  mechanical_drawing: {status: missing, needs_upload: [{item: mechanical_drawing, vendor_document: "Power Board ICD", how_to_obtain: vendor_request}]}
  thermal_limits: {status: complete}
  inhibits: {status: complete}
```

## BackboneProfile (profil d'épine dorsale)

Un profil d'épine dorsale fixe les broches d'empilement qui passent d'une carte à l'autre et ce qu'elles portent.
Il existe deux profils, tous deux fixés par décision du responsable : `GC-A` (un empilement PC/104, de 1U à 3U)
et `GC-B` (empilements courts reliés par un harnais ou un fond de panier de correspondance, 6U et 12U). Toute
broche qu'un profil ne cite pas est ouverte et ne passe jamais d'une carte à l'autre.

Un paramètre qui n'est pas encore décidé est enregistré comme tel : `board_pitch` dans les deux profils,
`battery_voltage_class` et la plage VBAT dans GC-B, ainsi que le connecteur et les broches de la liaison GC-B
(`link_signals[].pins_decided`). Le courant par broche (2,0 A) est une hypothèse accompagnée de sa source. Les rails
5 V et 3,3 V portent une tolérance supposée de 5 % de part et d'autre (4,75 à 5,25 V et 3,135 à 3,465 V) ; le
contrôle d'empilement compare donc les plages de tension sur les trois rails : une carte qui alimente un rail
doit rester dans la plage, et une carte qui s'y alimente doit l'accepter en entier.

### `gencube.profile/1`

#### `BackboneProfile`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.profile/1` | non | Nom et version du schéma. |
| `id` | texte | oui | Identifiant du profil : GC-A ou GC-B. |
| `name` | texte \| table de texte vers texte | oui | Nom affiché aux utilisateurs. |
| `sizes` | liste de SizeClass | oui | Tailles de satellite desservies par le profil. |
| `architecture` | `stack` \| `linked_stacks` | oui | stack : un seul empilement PC/104. linked_stacks : empilements courts reliés par un harnais ou un fond de panier de correspondance. |
| `provenance` | Provenance | non | Provenance par défaut des valeurs du profil. |
| `pins` | table de texte vers ProfilePin | oui | Broches du noyau du connecteur d'empilement. Les broches non citées sont ouvertes et ne passent jamais d'une carte à l'autre. |
| `default_pin_state` | `open` | non | État de toute broche non citée. |
| `link_signals` | liste de LinkSignal | non | Signaux portés entre les empilements (linked_stacks seulement). |
| `electrical` | Electrical | oui | Limites électriques. |
| `bus_rules` | BusRules | oui | Nombre de terminaisons et de jeux de résistances de tirage. |
| `board_pitch` | Parameter | oui | Pas entre cartes de la cage d'empilement, en millimètres. |
| `battery_voltage_class` | Parameter | oui | Classe de tension du bus batterie. |
| `mechanical` | ProfileMechanical | oui | Contour de carte et motif de trous. |
| `notes` | liste de texte | non | Remarques. |

#### `ProfilePin`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `function` | SignalFunction | oui | Fonction de la broche sur l'épine dorsale. |
| `pass_through` | vrai/faux | non | Vrai si la broche passe d'une carte à l'autre. Toute broche non citée est ouverte. |
| `note` | texte | non | Remarque. |

#### `LinkSignal`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `function` | texte | oui | Signal ou groupe de signaux (un nom de SignalFunction, ou un groupe tel que DEBUG_PORT). |
| `description` | texte \| table de texte vers texte | non | Son usage. |
| `pins_decided` | vrai/faux | non | Vrai une fois le connecteur et les broches fixés. |

#### `Electrical`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `pin_current_max` | Value | oui | Courant supposé par broche d'empilement, en ampères, avec sa source et sa confiance. |
| `rails` | table de SignalFunction vers Range | non | Plage de tension de chaque rail de l'épine dorsale, en volts. |

#### `BusRules`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `can_terminators_per_bus` | entier | oui | Nombre de terminaisons que doit avoir chaque bus CAN. |
| `i2c_pullup_sets_per_bus` | entier | oui | Nombre de jeux de résistances de tirage que doit avoir chaque bus I2C. |

#### `Parameter`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `status` | Decision | oui | decided ou undecided. |
| `value` | nombre \| texte | non | La valeur retenue ; null tant que rien n'est décidé. |
| `unit` | texte | non | Unité de la valeur. |
| `candidates` | liste de nombre \| texte | non | Valeurs à l'étude. |

#### `ProfileMechanical`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `outline_mm` | liste de nombre | oui | Contour de carte [x, y] en millimètres. |
| `hole_pattern` | texte | oui | Identifiant du motif de trous. |
| `holes` | liste de Hole | oui | Centres des trous. |
| `hole_diameter_mm` | nombre | oui | Diamètre de perçage. |
| `rod` | texte | oui | Taille des tiges de la cage d'empilement. |
| `connector_note` | texte | non | Position du connecteur H1/H2. |

#### `Hole`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `x` | nombre | oui | x en mm depuis le coin de carte opposé au connecteur, le long du bord de 90,17 mm. |
| `y` | nombre | oui | y en mm depuis le même coin. |

### Exemple commenté

Extrait de `data/profiles/gc-a.yaml`.

```yaml
schema: gencube.profile/1
id: GC-A
sizes: ["1U", "2U", "3U"]
architecture: stack
pins:
  H1-1: {function: CAN_A_L}
  H1-3: {function: CAN_A_H}
  H1-41: {function: I2C_A_SDA}
  H2-45: {function: VBAT}
  # ... the other core pins
electrical:
  pin_current_max: {value: 2.0, unit: A, confidence: assumed, source: {title: "GenCube research note 10, section B1.3"}}
  rails:
    VBAT: {min: 6.0, max: 8.4, unit: V}
bus_rules: {can_terminators_per_bus: 2, i2c_pullup_sets_per_bus: 1}
board_pitch: {status: undecided, value: null, unit: mm, candidates: [15.0, 15.24, 16.0]}
battery_voltage_class: {status: decided, value: "2S"}
mechanical:
  outline_mm: [90.17, 95.89]
  hole_pattern: pc104
  holes: [{x: 5.08, y: 5.08}, {x: 85.09, y: 5.08}, {x: 8.89, y: 90.805}, {x: 82.55, y: 90.805}]
  hole_diameter_mm: 3.2
  rod: M3
```

## Classes de port

`data/port_classes.yaml` définit les dix classes de port P1 à P10, avec leurs noms en anglais et en français. Un
port de pièce, une entrée de harnais et un contrat de charge utile désignent tous une classe de cette table. Les
identifiants de classe forment aussi une énumération dans le code ; un test maintient la concordance.

### `gencube.port_classes/1`

#### `PortClassTable`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.port_classes/1` | non | Nom et version du schéma. |
| `provenance` | Provenance | non | Origine des définitions de classes. |
| `classes` | table de PortClass vers PortClassDef | oui | Les dix classes. |

#### `PortClassDef`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | table de texte vers texte | oui | Nom, par langue. |
| `definition` | table de texte vers texte | oui | Définition électrique, par langue. |
| `platform_port` | table de texte vers texte | oui | Ce que fournit le côté plateforme, par langue. |
| `signals` | liste de SignalFunction | non | Fonctions de signal qu'un port de cette classe porte normalement. |

### Exemple commenté

Une classe de `data/port_classes.yaml`.

```yaml
schema: gencube.port_classes/1
classes:
  P4:
    name: {en: "TTL UART GNSS port", fr: "Port GNSS à UART TTL"}
    definition: {en: "3.3 V, one or two 3.3 V CMOS UARTs, pulse-per-second output, active antenna feed.", fr: "..."}
    platform_port: {en: "3V3, GND, TX, RX, PPS, reset; PPS routed to the computer and the attitude control unit.", fr: "..."}
    signals: [P3V3, GND, UART_TX, UART_RX, PPS, RESET]
```

## AdapterBuild (fichier de fabrication d'adaptateur)

Un fichier de fabrication d'adaptateur indique comment l'une des trois cartes vierges (`load_board`,
`power_system`, `computer`) est réalisée pour une carte du catalogue : quelles broches de l'épine dorsale sont
reliées à quelles broches de la carte et par quel pont, quelles broches de la carte restent ouvertes, et quelles
broches sont sorties vers des connecteurs de harnais, par classe de port. Un adaptateur est ouvert par défaut et
ne porte aucune fonction d'inhibition ; les lignes d'inhibition passent par le harnais.

Le contrôle d'empilement propose une carte vierge par carte : `power_system` pour les catégories `eps` et
`battery`, `computer` pour `obc`, `load_board` pour toute autre catégorie, `none` pour une carte qui n'emploie
que les broches du noyau, telles que le profil les définit. `proposal_to_build()` transforme une proposition en
projet de fichier de fabrication.

### `gencube.adapter/1`

#### `AdapterBuild`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.adapter/1` | non | Nom et version du schéma. |
| `id` | texte | oui | Identifiant du fichier de fabrication. |
| `blank` | AdapterBlank | oui | Carte vierge utilisée : load_board, power_system, computer ou none. |
| `target_part` | texte | oui | Identifiant de la pièce du catalogue pour laquelle l'adaptateur est fabriqué. |
| `target_options` | table de texte vers texte | non | Choix d'options de la pièce visée que la fabrication suppose. |
| `profile` | texte | oui | Identifiant du profil d'épine dorsale. |
| `provenance` | Provenance | non | Provenance par défaut. |
| `mapping` | liste de PinMap | non | Connexions réalisées, de la fonction de l'épine dorsale à la broche de la carte. |
| `blocked_pins` | liste de texte | non | Broches de la carte laissées ouvertes. Un adaptateur ne porte aucune fonction d'inhibition ; les lignes d'inhibition passent par le harnais. |
| `harness_breakouts` | liste de HarnessBreakout | non | Broches de la carte sorties vers des connecteurs de harnais, par classe de port. |
| `checks_required` | liste de texte \| table de texte vers texte | non | Contrôles à faire avant d'utiliser l'adaptateur. |
| `verification` | Verification | non | État de la vérification. |

#### `PinMap`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `function` | SignalFunction | oui | Fonction de l'épine dorsale transportée. |
| `backbone_pin` | texte | oui | Broche côté épine dorsale. |
| `board_pin` | texte | oui | Broche côté carte du catalogue. |
| `link` | texte | non | Identifiant du pont de soudure ou du cavalier qui réalise la connexion. |

#### `HarnessBreakout`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `port_class` | PortClass | oui | Classe de port de la sortie. |
| `connector` | texte | non | Connecteur sur l'adaptateur. |
| `board_pins` | liste de texte | non | Broches de la carte sorties. |
| `note` | texte | non | Remarque. |

#### `Verification`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `status` | VerificationStatus | non | Avancement de la vérification de la fabrication. |
| `note` | texte | non | Preuve ou remarque. |

### Exemple commenté

Extrait de `catalogue/adapters/spacelab.obdh2.gc-a.yaml`, écrit à partir du contrôle d'empilement de `examples/stack_conflict.yaml`.

```yaml
schema: gencube.adapter/1
id: spacelab.obdh2.gc-a
blank: computer
target_part: spacelab.obdh2
profile: GC-A
provenance: {confidence: derived, note: "Draft written by the stack check; not verified."}
mapping:
  - {function: I2C_A_SDA, backbone_pin: H1-41, board_pin: H1-41}
  - {function: VBAT, backbone_pin: H2-45, board_pin: H2-45}
  - {function: P3V3, backbone_pin: H2-27, board_pin: H1-45, link: L1}   # the board has 3.3 V on H1-45
  # ...
blocked_pins: [H1-7, H1-8, H1-9, H1-45, H1-46, H2-11, H2-12]            # shortened
checks_required:
  - {en: "Continuity test: every blocked pin open, every mapped pin connected, no short between neighbours.", fr: "..."}
verification: {status: not_started}
```

## UnitProtocol (protocole d'équipement)

Description déclarative du protocole de commande et de télémesure d'un équipement. Les gestionnaires de
périphériques du logiciel de vol, la base de données sol et les simulateurs en sont dérivés dans les phases
suivantes. Une fiche de pièce désigne son protocole par `protocol: <id>`.

`family` est l'une des sept familles de protocoles. `framing.style` et chaque `pattern` viennent de listes
fermées ; `custom` désigne une fonction écrite à la main, de sorte qu'un générateur sait où s'arrête sa
couverture. Les commandes et les champs de télémesure peuvent être rattachés à une opération ou à un champ de
l'interface générique de la classe d'équipement (`class_op`, `class_field`) ; ce qui n'est pas rattaché est une
extension propre au fabricant. Un fichier de protocole suit les mêmes niveaux qu'une fiche de pièce : un jeu de
commandes tiré d'un document de fabricant se range dans `protocols/` du magasin privé.

### `gencube.protocol/1`

#### `UnitProtocol`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.protocol/1` | non | Nom et version du schéma. |
| `id` | texte | oui | Identifiant de la description de protocole. |
| `unit_class` | Category | oui | Classe générique d'équipement à laquelle le protocole est rattaché. |
| `family` | ProtocolFamily | non | Famille de protocole. |
| `summary` | texte \| table de texte vers texte | non | Une ligne sur le protocole. |
| `provenance` | Provenance | non | Source, confiance et niveau par défaut. |
| `transports` | table de texte vers Transport | non | Transports possibles, par nom. |
| `framing` | FramingSpec | non | Tramage et somme de contrôle. |
| `timing` | Timing | non | Contraintes de temps. |
| `commands` | table de texte vers Command | non | Commandes, par nom. |
| `telemetry` | table de texte vers TelemetryItem | non | Éléments de télémesure, par nom. |
| `patterns` | liste de PatternUse | non | Transactions en plusieurs étapes. |
| `class_interface` | table de texte vers texte | non | Opération de la classe générique vers nom de commande, pour les opérations qui ne sont pas rattachées à une commande. |
| `status` | GroupStatus | non | Complétude de la description et éléments à téléverser. |
| `notes` | liste de texte | non | Remarques. |

#### `Transport`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `bus` | BusType | oui | Bus sur lequel fonctionne le protocole. |
| `address` | Value | non | Adresse I2C, identifiant CAN ou nœud CSP. |
| `port` | Value | non | Port CSP. |
| `speed` | Value | non | Débit. |
| `settings` | texte | non | Réglages UART. |
| `option` | texte | non | Choix de la fiche d'options de la pièce qui sélectionne ce transport, sous la forme nom=choix. |

#### `FramingSpec`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `style` | Framing | non | Tramage pris dans la liste fermée ; custom désigne une fonction écrite à la main. |
| `checksum` | texte | non | Règle de somme de contrôle. |
| `endian` | `little` \| `big` | non | Ordre des octets des champs à plusieurs octets. |
| `params` | table de texte vers quelconque | non | Paramètres du tramage. |
| `hook` | texte | non | Nom de la fonction écrite à la main quand style vaut custom. |

#### `Timing`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `min_gap_ms` | nombre | non | Temps minimal entre deux commandes. |
| `reply_delay_ms` | nombre | non | Attente entre l'écriture et la lecture. |
| `timeout_ms` | nombre | non | Délai d'attente de la réponse. |
| `retries` | entier | non | Nombre de nouvelles tentatives avant de déclarer l'équipement muet. |
| `watchdog_command` | texte | non | Commande qui réarme le chien de garde de l'équipement. |
| `watchdog_period_s` | nombre | non | Temps maximal entre deux réarmements du chien de garde. |

#### `Command`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `code` | liste de entier \| texte | non | Octets de commande, ou gabarit de texte pour un protocole ASCII. |
| `args` | liste de DataField | non | Arguments, dans l'ordre. |
| `reply` | liste de DataField | non | Champs de la réponse, dans l'ordre. |
| `reply_len` | entier | non | Longueur de la réponse en octets. |
| `pattern` | TransactionPattern | non | Schéma de transaction de cette commande. |
| `class_op` | texte | non | Opération de l'interface de classe générique correspondante. |
| `description` | texte \| table de texte vers texte | non | Ce que fait la commande. |

#### `DataField`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | texte | oui | Nom du champ. |
| `type` | texte | non | u8, i16, u32, f32, bytes, string, bitfield... |
| `offset` | entier | non | Décalage en octets dans la réponse ou le bloc d'arguments. |
| `bits` | liste de entier | non | [premier, dernier] bit pour un champ de bits. |
| `unit` | texte | non | Unité physique après conversion. |
| `convert` | Conversion | non | Conversion de la valeur brute en valeur physique. |
| `class_field` | texte | non | Champ de l'interface de classe générique correspondant. |
| `description` | texte \| table de texte vers texte | non | Signification du champ. |

#### `Conversion`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `kind` | `none` \| `linear` \| `polynomial` \| `lookup` \| `vendor_curve` | non | Type de conversion de la valeur brute en valeur physique. |
| `coefficients` | liste de nombre | non | Coefficients, du degré le plus bas au plus élevé. |
| `table` | table de texte vers nombre \| texte | non | Table de correspondance. |
| `curve` | texte | non | Nom d'une courbe du fabricant avec constantes propres à chaque exemplaire. |

#### `TelemetryItem`

Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `request` | liste de entier \| texte | non | Octets ou texte de la requête. |
| `reply_len` | entier | non | Longueur de la réponse en octets. |
| `fields` | liste de DataField | non | Champs de la réponse. |
| `pattern` | TransactionPattern | non | Schéma de transaction. |
| `period_s` | nombre | non | Période d'interrogation suggérée. |
| `description` | texte \| table de texte vers texte | non | Ce que l'élément rapporte. |

#### `PatternUse`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `use` | TransactionPattern | oui | Schéma pris dans la liste fermée. |
| `roles` | table de texte vers texte | non | Nom de la commande ou de la télémesure qui tient chaque rôle du schéma (arm, act, verify...). |
| `hook` | texte | non | Fonction écrite à la main quand use vaut custom. |

### Exemple commenté

Extrait de `examples/protocol_example.yaml`. L'équipement et ses codes sont fictifs.

```yaml
schema: gencube.protocol/1
id: example.antenna-release
unit_class: antenna_release
family: command_response
transports:
  primary: {bus: i2c, address: 0x31, speed: {value: 100000, unit: bit/s}}
framing: {style: none, checksum: none, endian: little}
timing: {min_gap_ms: 10, reply_delay_ms: 5, timeout_ms: 100, retries: 2, watchdog_command: kick, watchdog_period_s: 60}
commands:
  arm: {code: [0xAD], class_op: arm}
  deploy: {code: [0xA1], args: [{name: element, type: u8}, {name: burn_time_s, type: u8, unit: s}], class_op: deploy}
  kick: {code: [0xCC], pattern: periodic_kick}
telemetry:
  status:
    request: [0xC3]
    reply_len: 2
    pattern: write_then_read
    fields:
      - {name: armed, type: bitfield, bits: [0, 0], class_field: armed}
patterns:
  - {use: arm_then_act, roles: {arm: arm, act: deploy, verify: status}}
status: {status: complete}
```

## MissionProject (projet de mission)

Le fichier de référence unique d'une mission. Les bilans, les données de harnais, les fichiers d'adaptateur, les
tables du logiciel de vol, la campagne d'essais, le dossier de lancement et les projets de dossiers
réglementaires en sont tous dérivés ; rien de ce qui concerne une mission n'est conservé ailleurs.

- `size` vaut 1U, 2U, 3U, 6U ou 12U ; 4U n'est accepté qu'avec `custom_size: true`.
- `parts` énumère les pièces du catalogue retenues. `designator` nomme un exemplaire ; les tables de modes, les
  entrées de harnais et les liaisons radio s'y réfèrent. Une pièce d'un empilement a `stack` (le nom de
  l'empilement ; `main` pour GC-A) et `position` (1 à l'extrémité de référence). Une pièce hors empilement
  a `slot`.
- `operations.modes` est la table des modes. `power_w` donne la puissance par désignateur (et pour `payload`)
  dans chaque mode ; une pièce absente prend la consommation enregistrée pour ce mode dans sa fiche.
- `radio_plan` contient les emplacements réservés du plan de fréquences. Une fréquence reste à `null` tant
  qu'elle n'est pas coordonnée.
- `regulatory.route: canada_v1` sélectionne la voie de la version 1. Les dossiers produits à partir du fichier
  sont des projets soumis à l'appréciation de l'autorité.
- `organisation` est une référence à un profil d'organisation conservé dans le magasin privé. Les noms, les
  adresses et les autres données personnelles ne figurent jamais dans un fichier de mission.

`gencube validate FICHIER` contrôle le fichier et indique si la conception repose sur des données manquantes.
`gencube check stack FICHIER` lance le contrôle d'empilement sur chaque empilement.

### `gencube.mission/1`

#### `MissionProject`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.mission/1` | non | Nom et version du schéma. |
| `id` | texte | oui | Identifiant de la mission. |
| `identity` | MissionIdentity | oui | Nom, version et date de la référence. |
| `language` | `en` \| `fr` | non | Langue des documents produits. |
| `size` | SizeClass | oui | Taille du satellite. |
| `custom_size` | vrai/faux | non | Doit être vrai pour le 4U, qui est une taille sur mesure. |
| `profile` | texte | oui | Identifiant du profil d'épine dorsale (GC-A de 1U à 3U, GC-B pour 6U et 12U). |
| `organisation` | texte | non | Référence au profil de l'organisation (un fichier du magasin privé) ; jamais les détails eux-mêmes. |
| `orbit` | Orbit | non | Orbite. |
| `launch` | Launch | non | Hypothèse de lancement et fournisseur. |
| `payload` | PayloadDefinition | non | Définition de la charge utile par rapport à un PayloadContract. |
| `parts` | liste de SelectedPart | non | Pièces choisies, avec options et position. |
| `harness` | liste de HarnessChoice | non | Choix de harnais. |
| `operations` | Operations | non | Concept d'opérations et table des modes. |
| `ground_stations` | liste de GroundStation | non | Stations sol. |
| `radio_plan` | liste de RadioLink | non | Liaisons radio et emplacements réservés du plan de fréquences. |
| `regulatory` | Regulatory | non | Voie réglementaire. |
| `notes` | liste de texte | non | Remarques. |

#### `MissionIdentity`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | texte | oui | Nom de la mission. |
| `short_name` | texte | non | Nom court employé dans les noms de fichiers. |
| `version` | texte | non | Version de cette référence. |
| `date` | texte | non | Date de cette référence, AAAA-MM-JJ. |
| `description` | texte \| table de texte vers texte | non | Un paragraphe sur la mission. |

#### `Orbit`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `type` | `sso` \| `leo_inclined` \| `iss` \| `other` \| `undecided` | non | Famille d'orbite. |
| `altitude_km` | Value | non | Altitude moyenne. |
| `inclination_deg` | Value | non | Inclinaison. |
| `ltan` | texte | non | Heure locale du nœud ascendant pour une orbite héliosynchrone. |
| `lifetime_years` | Value | non | Durée de vie prévue de la mission. |

#### `Launch`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `baseline` | `rideshare_free_flyer` \| `iss_deployment` \| `other` | non | Hypothèse de lancement. La version 1 couvre le lancement partagé en vol libre. |
| `provider` | texte | non | Fournisseur ou courtier de lancement ; null tant qu'il n'est pas choisi. |
| `deployer` | texte | non | Modèle de déployeur ; null tant qu'il n'est pas choisi. |
| `qualification_route` | `fleet` \| `protoflight` \| `undecided` | non | fleet : un modèle de qualification, puis une recette par modèle de vol. |
| `date` | texte | non | Date ou trimestre de lancement prévu. |

#### `PayloadDefinition`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | texte | oui | Nom de la charge utile. |
| `contract` | texte | oui | Identifiant du PayloadContract pour lequel la charge utile est conçue. |
| `part` | texte | non | Identifiant de pièce du catalogue quand la charge utile en est une. |
| `description` | texte \| table de texte vers texte | non | Ce que fait la charge utile. |
| `mass` | Value | non | Masse de la charge utile en grammes. |
| `volume_mm` | Value | non | Enveloppe de la charge utile [x, y, z]. |
| `power` | table de texte vers Value | non | Puissance consommée par rail, en watts. |
| `data_interfaces` | liste de PortClass | non | Classes de port utilisées par la charge utile. |
| `thermal_class` | ThermalClass | non | Classe thermique dont la charge utile a besoin. |
| `fov_notes` | texte \| table de texte vers texte | non | Besoins de champ de vue. |

#### `SelectedPart`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `designator` | texte | oui | Nom de cet exemplaire dans la mission (eps, obc, rw-x). Les tables de modes et les entrées de harnais l'emploient. |
| `part` | texte | oui | Identifiant de pièce du catalogue. |
| `options` | table de texte vers texte | non | Choix retenus dans la fiche d'options, du nom de l'option au nom du choix. |
| `stack` | texte | non | Empilement où se trouve la pièce (main pour GC-A ; un nom d'empilement pour GC-B). null pour une pièce hors empilement. |
| `position` | entier | non | Position dans l'empilement, 1 à l'extrémité de référence. |
| `slot` | texte | non | Plateau, panneau ou face pour une pièce hors empilement. |
| `adapter` | texte | non | Identifiant de l'AdapterBuild utilisé. |
| `quantity` | entier | non | Nombre d'exemplaires montés. |
| `note` | texte | non | Remarque. |

#### `HarnessChoice`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `id` | texte | oui | Identifiant du harnais. |
| `from` | texte | oui | Origine, sous la forme désignateur ou désignateur.port. |
| `to` | texte | oui | Destination, sous la forme désignateur ou désignateur.port. |
| `port_class` | PortClass | non | Classe de port de la liaison. |
| `note` | texte | non | Remarque. |

#### `Operations`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `concept` | texte \| table de texte vers texte | non | Concept d'opérations en quelques phrases. |
| `modes` | table de texte vers Mode | non | Table des modes : de l'identifiant du mode à sa définition et à la puissance par équipement. |
| `initial_mode` | texte | non | Mode après le déploiement. |

#### `Mode`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | texte \| table de texte vers texte | non | Nom du mode affiché aux utilisateurs. |
| `description` | texte \| table de texte vers texte | non | Ce que fait le satellite dans ce mode. |
| `duty` | Value | non | Fraction de l'orbite passée dans ce mode. |
| `power_w` | table de texte vers Value | non | Puissance par désignateur dans ce mode, en watts. Une pièce absente prend sa consommation enregistrée pour ce mode. |

#### `GroundStation`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `name` | texte | oui | Nom de la station. |
| `latitude_deg` | nombre | non | Latitude. |
| `longitude_deg` | nombre | non | Longitude. |
| `altitude_m` | nombre | non | Altitude. |
| `bands` | liste de texte | non | Bandes desservies par la station. |
| `operator` | texte | non | Exploitant. |

#### `RadioLink`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `id` | texte | oui | Identifiant de la liaison. |
| `radio` | texte | non | Désignateur de la radio. |
| `direction` | `uplink` \| `downlink` \| `both` | oui | Sens. |
| `band` | texte | non | Nom de la bande (UHF, S, X). |
| `service` | texte | non | Service de radiocommunication demandé. |
| `frequency_mhz` | Value | non | Fréquence centrale ; null tant qu'elle n'est pas coordonnée. |
| `bandwidth_khz` | Value | non | Largeur de bande occupée. |
| `status` | `placeholder` \| `requested` \| `coordinated` \| `licensed` | non | État de l'assignation. |

#### `Regulatory`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `route` | `canada_v1` \| `other` \| `undecided` | non | canada_v1 : ISDE, UIT par l'intermédiaire d'ISDE, LSTS, décision sur les débris SMSE-009-26, UIRA, dossier du fournisseur de lancement. |
| `amateur_satellite_service` | vrai/faux | non | Vrai si la mission fait sa demande dans le service d'amateur par satellite. |
| `remote_sensing` | vrai/faux | non | Vrai si la mission emporte un capteur pouvant exiger une licence au titre de la LSTS. |
| `notes` | liste de texte | non | Remarques. Les dossiers produits à partir de ce fichier sont des projets soumis à l'appréciation de l'autorité. |

### Exemple commenté

Version abrégée de `examples/mission_3u.yaml`.

```yaml
schema: gencube.mission/1
id: example-3u
identity: {name: "Example 3U Earth observation mission", version: "0.1", date: "2026-12-15"}
language: fr
size: "3U"
profile: GC-A
orbit: {type: sso, altitude_km: {value: 500, unit: km, confidence: assumed}, ltan: "10:30"}
launch: {baseline: rideshare_free_flyer, qualification_route: fleet}
payload:
  name: "Camera"
  contract: 3u-gc-a
  mass: {ref: "contract:3u-gc-a#mass_max"}
  data_interfaces: [P3, P8]
  thermal_class: T1
parts:
  - {designator: eps, part: isispace.iceps2-ieps-compact-eps, stack: main, position: 1}
  - {designator: obc, part: acubesat.obc-adcs.v2-5, stack: main, position: 2}
  - {designator: radio, part: libre-space.satnogs-comms.v0-3, stack: main, position: 3}
  - {designator: tray, part: gencube.mech.unit-tray, slot: "payload bay"}
harness:
  - {id: W1, from: obc, to: payload, port_class: P3}
operations:
  initial_mode: safe
  modes:
    safe: {name: {en: "Safe", fr: "Survie"}}
    imaging: {name: {en: "Imaging", fr: "Prise de vue"}, power_w: {payload: {value: 3.0, unit: W, confidence: assumed}}}
radio_plan:
  - {id: ttc, radio: radio, direction: both, band: UHF, status: placeholder}
regulatory: {route: canada_v1, remote_sensing: true}
```

## PayloadContract (contrat de charge utile)

Ce que la plateforme offre à une charge utile pour une taille et un profil donnés : enveloppe, masse, puissance
par rail, interfaces de données par classe de port, classe thermique et notes sur le champ de vue. La charge
utile d'une mission désigne le contrat pour lequel elle est conçue. Les cinq contrats de
`data/payload_contracts/` contiennent des valeurs provisoires de la phase 0, toutes marquées `assumed` ; les
analyses les remplaceront par des valeurs établies par calcul.

### `gencube.payload_contract/1`

#### `PayloadContract`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.payload_contract/1` | non | Nom et version du schéma. |
| `id` | texte | oui | Identifiant du contrat. |
| `size` | SizeClass | oui | Taille du satellite. |
| `profile` | texte | oui | Identifiant du profil d'épine dorsale. |
| `provenance` | Provenance | non | Provenance par défaut ; assumed tant que l'analyse n'a pas établi les valeurs. |
| `volume_mm` | Value | oui | Enveloppe de la charge utile [x, y, z] en millimètres. |
| `mass_max` | Value | oui | Masse maximale de la charge utile en grammes. |
| `power` | table de texte vers Value | non | Puissance disponible par rail (P5V, P3V3, VBAT) en watts, en moyenne orbitale. |
| `power_peak` | table de texte vers Value | non | Puissance de crête par rail, en watts. |
| `data_interfaces` | liste de PortClass | non | Classes de port offertes à la charge utile. |
| `thermal_class` | ThermalClass | non | Classe d'interface thermique offerte. |
| `fov_notes` | texte \| table de texte vers texte | non | Notes sur le champ de vue et les ouvertures. |
| `notes` | liste de texte | non | Remarques. |

### Exemple commenté

`data/payload_contracts/1u-gc-a.yaml`, version abrégée.

```yaml
schema: gencube.payload_contract/1
id: 1u-gc-a
size: "1U"
profile: GC-A
provenance: {source: {title: "GenCube Phase 0 placeholder"}, confidence: assumed}
volume_mm: {value: [90, 96, 40], unit: mm}
mass_max: {value: 300, unit: g}
power:
  P5V: {value: 1.0, unit: W}
  P3V3: {value: 0.5, unit: W}
data_interfaces: [P1, P3, P7]
thermal_class: T0
```

## StackList et le contrôle d'empilement

Une simple liste de cartes dans l'ordre de l'empilement, pour `gencube check stack` et `check_stack()`. Le
contrôle accepte aussi un fichier de mission. Les options sont d'abord appliquées à chaque carte. Une broche
marquée `optional` compte comme connectée.

Pour chacune des 104 broches, le contrôle donne un état :

| État | Signification |
|---|---|
| `unused` | aucune carte n'emploie la broche |
| `single` | une seule carte l'emploie |
| `agree` | les cartes qui l'emploient portent la même fonction |
| `agree_class` | même type de signal, autre instance de bus (I2C A et B, CAN A et B, masse et masse analogique) |
| `conflict` | alimentation contre masse ou signal, masse contre signal, deux alimentations incompatibles, deux sorties sur une broche, deux signaux différents ; ou une carte dont la plage de tension sur VBAT, 5 V ou 3,3 V ne convient pas au rail du profil |
| `core_violation` | une carte emploie une broche du noyau du profil pour une autre fonction |

Sur une broche du noyau, chaque carte est jugée par rapport au profil ; entre cartes, seule la présence d'un
second pilote est signalée. Le contrôle signale ensuite les conflits d'adresse I2C et d'identifiant de nœud CAN
par instance de bus, le nombre de jeux de résistances de tirage et de terminaisons par rapport aux règles du
profil, un bus que le profil ne porte pas, et les risques de mise à la masse (plus d'une carte reliée
directement, une carte reliée directement qui n'est pas le système d'alimentation, une classe inconnue, un
équipement RF à inscrire).

Une broche enregistrée comme `CAN_A_UNSPEC` (la source nomme le bus CAN sans préciser la ligne) est signalée
sur une broche CAN du noyau comme « à confirmer », avec un avertissement, et la broche figure dans
`confirm_pins` de la proposition de la carte. Elle ne compte jamais comme un conflit. I2C-B garde H1-21 (SCL)
et H1-23 (SDA) par décision du responsable : une carte qui emploie l'une de ces broches pour autre chose reçoit
la violation du noyau et une seconde ligne indiquant qu'elle se monte sur un adaptateur qui laisse la broche
ouverte.

Pour chaque carte, il propose la carte vierge et trois listes de broches : `mapped_pins` passent tout droit
(broches du noyau employées comme le profil les définit) ; `blocked_pins` restent ouvertes (toute autre broche
employée par la carte) ; `hazard_pins` sont les broches bloquées qui causeraient un dommage si elles passaient.
`remapped` propose un pont quand la carte n'a une fonction du noyau que sur une broche éloignée de la position
du profil.

Le résultat porte un rapport `completeness`. Quand une pièce de l'empilement n'a pas de brochage, de limites
électriques ou de données de masse, le résultat est marqué incomplet et énumère ce qu'il faut téléverser. La
commande renvoie 1 si elle a trouvé une erreur, 0 sinon.

### `gencube.stack/1`

#### `StackList`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `schema` | `gencube.stack/1` | non | Nom et version du schéma. |
| `profile` | texte | oui | Identifiant du profil d'épine dorsale. |
| `description` | texte \| table de texte vers texte | non | Ce qu'est l'empilement. |
| `boards` | liste de StackBoard | oui | Cartes, dans l'ordre de l'empilement. |

#### `StackBoard`

| Champ | Type | Obligatoire | Signification |
|---|---|---|---|
| `part` | texte | oui | Identifiant de pièce du catalogue. |
| `options` | table de texte vers texte | non | Choix retenus dans la fiche d'options. |

### Exemple commenté

`examples/stack_conflict.yaml` : trois cartes de matériel ouvert. Le contrôle signale une alimentation contre la masse sur H1-45 et H1-46.

```yaml
schema: gencube.stack/1
profile: GC-A
boards:
  - part: spacelab.obdh2
  - part: acubesat.obc-adcs.v2-5
  - part: libre-space.satnogs-comms.v0-3
    options: {}
```

## Vocabulaires contrôlés

Toutes les listes ci-dessous sont fermées (`gencube.core.vocab`). Un fichier qui emploie un autre mot échoue à la
validation. Ajoutez un mot au code, aux deux catalogues de messages s'il est affiché aux utilisateurs, et à ce
document avant de l'employer dans des données.

| Liste | Valeurs |
|---|---|
| `AdapterBlank` | `none`, `load_board`, `power_system`, `computer` |
| `BusType` | `i2c`, `can`, `uart`, `rs422`, `rs485`, `spi`, `spacewire`, `ethernet`, `lvds`, `usb`, `analogue`, `discrete`, `other` |
| `Category` | `structure`, `eps`, `battery`, `solar_panel`, `obc`, `uhf_radio`, `sband_tx`, `xband_tx`, `antenna`, `antenna_release`, `adcs_integrated`, `reaction_wheel`, `magnetorquer`, `sun_sensor`, `star_tracker`, `magnetometer`, `gnss`, `propulsion`, `camera`, `payload_processor`, `deployable`, `harness_adapter`, `adapter_board`, `mechanical_adapter`, `carrier_board`, `reference_backbone`, `custom` |
| `Confidence` | `confirmed`, `extracted`, `second_hand`, `derived`, `assumed`, `unknown` |
| `DataGroup` | `pins`, `electrical_limits`, `grounding`, `command_set`, `mechanical_drawing`, `thermal_limits`, `inhibits` |
| `Decision` | `decided`, `undecided` |
| `Direction` | `in`, `out`, `bidir`, `passive`, `unknown` |
| `ExportStatus` | `none_known`, `permit_required`, `controlled`, `unknown` |
| `Fitted` | `fitted`, `not_fitted`, `optional`, `unknown` |
| `Fitting` | `fixed`, `optional`, `unknown` |
| `Framing` | `none`, `slip_crc16_ccitt`, `esc_1f_som_eom`, `sync_len_crc32`, `ubx`, `ascii_line_crc32`, `ascii_bracket_crc16_xmodem`, `csp`, `custom` |
| `GroundingClass` | `rc_tied`, `isolated`, `hard_tied`, `rf`, `unknown` |
| `GroupState` | `complete`, `partial`, `missing`, `not_applicable` |
| `HowToObtain` | `vendor_download`, `vendor_request`, `with_purchase`, `nda`, `open_repository`, `measure`, `unknown` |
| `InhibitKind` | `rbf`, `kill`, `separation`, `other` |
| `MechanicalAdapterKind` | `end_adapter`, `mid_stack_tie`, `unit_tray`, `panel_bracket` |
| `PortClass` | `P1`, `P2`, `P3`, `P4`, `P5`, `P6`, `P7`, `P8`, `P9`, `P10` |
| `ProtocolFamily` | `register_map`, `command_response`, `ascii`, `csp`, `binary_framed`, `canopen`, `analogue_discrete`, `unknown` |
| `SignalFunction` | `I2C_A_SDA`, `I2C_A_SCL`, `I2C_B_SDA`, `I2C_B_SCL`, `CAN_A_L`, `CAN_A_H`, `CAN_B_L`, `CAN_B_H`, `CAN_A_UNSPEC`, `P5V`, `P3V3`, `VBAT`, `P_OTHER`, `SW_OUT`, `SW_EN`, `GND`, `AGND`, `CHASSIS`, `UART_TX`, `UART_RX`, `RS4XX`, `SPI_SCK`, `SPI_MOSI`, `SPI_MISO`, `SPI_CS`, `GPIO`, `PPS`, `RESET`, `SHUTDOWN`, `INH_RBF`, `INH_SEP`, `INH_KILL`, `RF`, `ANALOG`, `DEBUG`, `HS_DATA`, `RESERVED`, `NC`, `OTHER` |
| `SizeClass` | `1U`, `2U`, `3U`, `4U`, `6U`, `12U` |
| `ThermalClass` | `T0`, `T1`, `T2`, `T3`, `T4`, `unknown` |
| `Tier` | `public`, `private` |
| `TransactionPattern` | `write_then_read`, `poll_until_flag`, `start_wait_fetch`, `read_modify_write`, `arm_then_act`, `periodic_kick`, `stream_parse`, `custom` |
| `VerificationStatus` | `not_started`, `designed`, `built`, `tested` |

Les fonctions de signal se répartissent en types qu'emploie le contrôle d'empilement : alimentation (`P5V`, `P3V3`,
`VBAT`, `P_OTHER`, `SW_OUT`), masse (`GND`, `AGND`, `CHASSIS`), non connecté (`NC`) et signal (toutes les autres).
`gencube.core.signals.guess_function` propose une fonction à partir du nom de signal d'un fabricant, à l'usage des
outils d'importation ; son résultat est un point de départ à relire, et un nom qu'il ne sait pas classer devient
`OTHER`.
