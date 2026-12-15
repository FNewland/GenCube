# GenCube core schema

This is the reference for every file type of the GenCube core (`gencube.core`). The tables are written from the
models by `tools/gen_schema_doc.py`; edit the models, `docs/fields.fr.yaml` or `docs/schema_text.yaml`, then run the tool.

Rules that hold for every file:

- A file is YAML and starts with `schema: gencube.<type>/<version>`. The key selects the model. JSON Schemas of
  all types are in `schemas/` (`gencube schema export` rewrites them).
- An unknown key is an error, and so is a key written twice.
- Keys, identifiers and vocabulary words are English. Text shown to users may be one string or one string per
  language: `{en: "...", fr: "..."}`.
- A table keyed by a name (pins, connectors, ports, options, commands) is a mapping. This lets the private store
  add or replace one entry of a public record.
- Unknown is a valid state. Leave a value out, or write `null`, when the source does not give it.

Record ids are lower case, with digits, dots and hyphens (`vendor.model-variant`). The file of a record is
`<id>.yaml` in `catalogue/parts/`, `catalogue/protocols/`, `catalogue/adapters/`, `data/profiles/` or
`data/payload_contracts/`, and in `parts/`, `protocols/`, `adapters/` of the private store.

## Values with provenance

Every recorded value can carry its unit, its source, a confidence and a tier. A value is written bare
(`mass: 100`) or as a mapping. A bare value, and any field left empty in a mapping, takes the default
`provenance` of its record. A range is written `[min, max]` or as a mapping.

Confidence words: `confirmed` (read in the source by a person, or checked against it), `extracted` (read by text
extraction and not yet checked), `second_hand` (reported by someone other than the maker), `derived` (computed
from recorded values), `assumed` (a stated working assumption), `unknown`.

The tier is never written in a repository file. The loader sets it: `public` for values from the repository,
`private` for values from the private store. A repository file that marks a value `private` is refused.

A value can point at a value of another file: `{ref: "kind:id#dotted.path"}`, with kind one of `part`,
`protocol`, `adapter`, `profile`, `contract`. The loader copies the target's value together with its source and
confidence, keeps the reference in `ref`, and writes the reference (not the copy) when the file is saved. A
reference to a private value yields a private value. Loops and dead references are errors.

#### `Source`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `title` | text | yes | Title of the document, repository or page. |
| `rev` | text | no | Revision, issue or date of the document. |
| `url` | text | no | Where the document was found. |
| `page` | text \| integer | no | Page, table or section holding the value. |
| `licence` | text | no | Licence of the source, when it states one. |
| `note` | text | no | Anything a reader needs to know about this source. |

#### `Provenance`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `source` | Source | no | Source document. Inherits the record default when absent. |
| `confidence` | Confidence | no | Trust level. Inherits the record default when absent. |
| `tier` | Tier | no | public or private. Set by the loader from the store the value came from. |
| `note` | text | no | Free remark on this value. |

#### `Value`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `value` | scalar \| list of scalar | no | The value. null means unknown. |
| `unit` | text | no | Unit of measure (SI symbol, or g, mm, degC, W, V, A, ohm). |
| `ref` | text | no | Reference to a value in another file, as kind:id#dotted.path. The loader fills in the value. |

#### `Range`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `min` | number | no | Lower limit. null means unknown. |
| `max` | number | no | Upper limit. null means unknown. |
| `unit` | text | no | Unit of both limits. |
| `ref` | text | no | Reference to a range in another file, as kind:id#dotted.path. |

### Worked example

Three ways to write a value, and a reference.

```yaml
mass: 100                                   # bare: record default provenance
mass: {value: 100, unit: g, confidence: confirmed,
       source: {title: "Unit datasheet", rev: "3.2", page: 14}}
voltage: [6.0, 8.4]                         # a range
current_max: {ref: "profile:GC-A#electrical.pin_current_max"}
```

## PartRecord

One catalogue part: a board, a unit, an adapter or a mechanical part. Later phases read everything they need
about a part from this record.

- `stack.pins` holds the H1/H2 pin table. Each pin has a `function` from the controlled list and the
  `vendor_name` exactly as the source writes it. A pin the source does not mention is left out; a pin the
  source states as unconnected is `NC`.
- `options` is the option sheet. Each choice carries a `patch`: a partial part record merged onto the record
  when the choice is taken (`null` removes a key). `apply_options(part, {option: choice})` returns the part as
  ordered. An option without a chosen choice and without a default is left unapplied.
- `ports` assigns each functional interface to one of the ten port classes of `data/port_classes.yaml`.
- `buses` lists data buses. For I2C and CAN on the stack, `instance` (A or B), `address` or `node_id`,
  `pullups` and `termination` feed the stack check.
- `completeness` gives, for each of the seven data groups, a status and the list of what to upload with the
  vendor document that holds it. See `DATA_TIERS.md`.
- A mechanical adapter (end adapter, mid-stack tie, unit tray, panel bracket) is a part of category
  `mechanical_adapter`; `mechanical.adapter_kind` and `mechanical.joins` say which interface patterns it joins.
- `export_control.status` is `none_known`, `permit_required`, `controlled` or `unknown`. Only vendor-published
  values are recorded for a controlled part.

### `gencube.part/1`

#### `PartRecord`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.part/1` | no | Schema name and version. |
| `id` | text | yes | Unique slug of the part (and variant) in the catalogue. |
| `identity` | Identity | yes | Maker, model, variant, revision. |
| `category` | Category | yes | Part category from the closed list. |
| `summary` | text \| map of text to text | no | One line on what the part is. |
| `open_hardware` | true/false | no | True when the design files are published under an open licence. |
| `licence` | text | no | Licence of the design, for open hardware. |
| `provenance` | Provenance | no | Default source, confidence and tier of every value in the record. |
| `options` | map of text to Option | no | Option sheet. |
| `stack` | StackConnector | no | Stack connector and its pin table. |
| `connectors` | map of text to Connector | no | Other connectors by reference designator. |
| `ports` | map of text to Port | no | Functional ports by name, each with a port class. |
| `power` | Power | no | Supplies, outputs and loads by mode. |
| `buses` | list of Bus | no | Data buses with addresses and settings. |
| `mechanical` | Mechanical | no | Outline, holes, mass, heights. |
| `thermal` | Thermal | no | Temperature ranges, dissipation and thermal class. |
| `grounding` | Grounding | no | Grounding class and hole tie. |
| `inhibits` | list of Inhibit | no | Switch wiring. |
| `protocol` | text | no | Id of the UnitProtocol that describes the command set. |
| `export_control` | ExportControl | no | Export-control status and its basis. |
| `heritage` | Heritage | no | Flight heritage. |
| `commercial` | Commercial | no | Price and lead time. |
| `completeness` | Completeness | no | Status per data group and what to upload. |
| `notes` | list of text | no | Remarks that fit nowhere else. |

#### `Identity`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `vendor` | text | yes | Maker or project name. |
| `model` | text | yes | Product name as the maker writes it. |
| `variant` | text | no | Ordered variant that changes the interface. |
| `revision` | text | no | Hardware revision the record describes. |
| `url` | text | no | Product or repository page. |

#### `Option`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `description` | text \| map of text to text | no | What the option selects. |
| `choices` | map of text to OptionChoice | yes | Choices by name. |
| `default` | text | no | Choice assumed when a design names none. null when the source gives no default. |

#### `OptionChoice`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `description` | text \| map of text to text | no | What ordering this choice changes. |
| `patch` | map of text to any | no | Partial part record merged onto the record when the choice is taken; null removes a key. |

#### `StackConnector`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `type` | `PC104-H1H2` \| `none` \| `other` \| `unknown` | no | PC104-H1H2 for the 2 x 52 pin CubeSat stack connector; none when the part has no stack connector. |
| `part_number` | text | no | Connector part number fitted. |
| `stack_through` | true/false | no | True when the pins pass through to the board below. |
| `height_mm` | Value | no | Connector body height above the board. |
| `pins` | map of text to PinAssignment | no | Pin table keyed by H1-1 .. H2-52. Pins left out are not stated by the source. |

#### `PinAssignment`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `function` | SignalFunction | yes | What the pin does, from the controlled list. |
| `vendor_name` | text | no | Signal name exactly as the source writes it. |
| `direction` | Direction | no | Seen from the board; out on a power pin means the board feeds the rail. |
| `level` | text | no | Logic or supply level as stated by the source (3V3, 5V, VBAT...). |
| `voltage` | Range | no | Voltage range on the pin, in volts. |
| `current_limit` | Value | no | Largest current the pin or its channel may carry, in amperes. |
| `fitting` | Fitting | no | fixed, or optional when the connection depends on an order option or link. |
| `option` | text | no | Name of the option-sheet entry that controls this pin. |
| `channel` | text | no | Channel or bus instance label (switched output 3, UART 1). |

#### `Connector`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `function` | text | no | What the connector is for. |
| `type` | text | no | Connector family and pin count. |
| `part_number` | text | no | Part number on the unit. |
| `mate` | text | no | Mating part number. |
| `pins` | map of text to PinAssignment | no | Pin table keyed by the pin number or wire colour the source uses. |
| `note` | text | no | Remark, such as a pin table the source gives only in prose. |

#### `Port`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `port_class` | PortClass | yes | One of the ten port classes of data/port_classes.yaml. |
| `connector` | text | no | Key of the connector in connectors, or stack. |
| `description` | text | no | What the port connects to. |
| `front_end` | text | no | For class P5: current or voltage output. |

#### `Power`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `supplies` | list of Supply | no | Supplies the part needs. |
| `outputs` | list of Output | no | Supplies the part provides. |
| `loads` | map of text to Value | no | Power drawn by mode name, in watts. |

#### `Supply`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | text | yes | Supply name as the source writes it. |
| `rail` | SignalFunction | no | Backbone rail it is normally fed from, when known. |
| `voltage` | Range | no | Accepted input range in volts. |
| `current_max` | Value | no | Largest input current in amperes. |
| `connector` | text | no | Connector key, or stack. |

#### `Output`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | text | yes | Output name as the source writes it. |
| `rail` | SignalFunction | no | Backbone rail it feeds, when it feeds one. |
| `voltage` | Range | no | Output voltage range in volts. |
| `current_limit` | Value | no | Current limit or trip point in amperes. |
| `switched` | true/false | no | True when the output can be commanded on and off. |
| `channels` | integer | no | Number of identical channels this entry stands for. |

#### `Bus`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `type` | BusType | yes | Bus type. |
| `instance` | `A` \| `B` | no | Backbone bus instance for I2C and CAN on the stack. |
| `connector` | text | no | Connector key, or stack. |
| `address` | Value | no | I2C address (7-bit), as a number. |
| `node_id` | Value | no | CAN or CSP node id. |
| `bitrate` | Value | no | Bit rate in bit/s. |
| `settings` | text | no | UART settings such as 115200 8N1. |
| `pullups` | Fitted | no | I2C pull-up set on this board. |
| `pullup_ohm` | Value | no | Pull-up resistance. |
| `termination` | Fitted | no | CAN or RS-4xx terminator on this board. |
| `protocol` | text | no | Higher-layer protocol name as the source states it (CSP, NSP...). |
| `note` | text | no | Remark. |

#### `Mechanical`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `size_mm` | Value | no | Outline as [x, y, z] in millimetres. |
| `hole_pattern` | text | no | Id of the mounting hole pattern (pc104 for the four-hole stack pattern). |
| `mounting` | text | no | How a unit that is not a stack board mounts. |
| `mass` | Value | no | Mass in grams. |
| `height_above_mm` | Value | no | Tallest component above the board. |
| `height_below_mm` | Value | no | Tallest component below the board. |
| `cog_mm` | Value | no | Centre of gravity as [x, y, z], when the maker gives it. |
| `drawing` | text | no | Name of the drawing or CAD file that holds the outline. |
| `adapter_kind` | MechanicalAdapterKind | no | For category mechanical_adapter: which of the four adapter kinds. |
| `joins` | list of text | no | For category mechanical_adapter: ids of the interface patterns it joins. |

#### `Thermal`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `operating` | Range | no | Operating temperature range in degC. |
| `survival` | Range | no | Non-operating temperature range in degC. |
| `dissipation` | map of text to Value | no | Heat dissipated by mode name, in watts. |
| `thermal_class` | ThermalClass | no | Thermal interface class T0 to T4. |

#### `Grounding`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `grounding_class` | GroundingClass | no | Grounding class of the part. |
| `mounting_holes` | MountingHoleTie | no | Mounting-hole tie details. |
| `note` | text | no | Remark. |

#### `MountingHoleTie`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `tie` | text | no | How the mounting holes connect to 0 V, in the maker's words. |
| `resistance_ohm` | number | no | Resistance from holes to 0 V. |
| `capacitance_nf` | number | no | Capacitance from holes to 0 V. |
| `option` | text | no | Order option that changes the tie. |

#### `Inhibit`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `kind` | InhibitKind | yes | Which switch. |
| `wiring` | text \| map of text to text | no | What the switch breaks or closes. |
| `connector` | text | no | Connector key, or stack. |
| `pins` | list of text | no | Pins the switch connects to. |

#### `ExportControl`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `status` | ExportStatus | no | Export-control status as far as it is known. |
| `basis` | text | no | Regulation, list entry or vendor statement the status rests on. |

#### `Heritage`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `trl` | Value | no | Technology readiness level stated by the maker. |
| `missions` | list of text | no | Missions the part has flown on, as stated by sources. |
| `note` | text | no | Remark. |

#### `Commercial`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `price` | Value | no | List price with its currency as unit. |
| `lead_time_weeks` | Value | no | Lead time in weeks. |
| `url` | text | no | Where the price was read. |

#### `Completeness`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `pins` | GroupStatus | no | Connector pin tables. |
| `electrical_limits` | GroupStatus | no | Voltage ranges and current limits. |
| `grounding` | GroupStatus | no | Grounding class and mounting-hole tie. |
| `command_set` | GroupStatus | no | Command and telemetry protocol. |
| `mechanical_drawing` | GroupStatus | no | Outline, holes and component heights. |
| `thermal_limits` | GroupStatus | no | Temperature ranges and dissipation. |
| `inhibits` | GroupStatus | no | Switch wiring. |

#### `GroupStatus`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `status` | GroupState | yes | complete, partial, missing or not_applicable. |
| `needs_upload` | list of UploadItem | no | What to upload, and the document that holds it. |

#### `UploadItem`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `item` | text | yes | What is missing, as a short key or phrase (stack pin table, I2C address). |
| `vendor_document` | text | no | Title of the vendor document that holds it. |
| `how_to_obtain` | HowToObtain | no | How a user can get that document. |
| `note` | text \| map of text to text | no | Remark for the user. |

### Worked example

A made-up power board with one option. The pin table shown here would sit in the private store for a commercial part.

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

## BackboneProfile

A backbone profile fixes which stack pins pass between boards and what they carry. Two profiles exist, both set
by owner ruling: `GC-A` (one PC/104 stack, 1U to 3U) and `GC-B` (short stacks joined by a harness or mapping
backplane, 6U and 12U). Every pin that a profile does not list is open and never passes between boards.

A parameter that is not decided yet is recorded as such: `board_pitch` in both profiles, `battery_voltage_class`
and the VBAT range in GC-B, and the connector and pins of the GC-B link (`link_signals[].pins_decided`). The
per-pin current (2.0 A) is an assumption with its source. The 5 V and 3.3 V rails carry an assumed tolerance of
5 % either way (4.75 to 5.25 V and 3.135 to 3.465 V), so the stack check compares voltage ranges on all three
rails; a board that feeds a rail must stay inside the range, and a board that draws from it must accept all of it.

### `gencube.profile/1`

#### `BackboneProfile`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.profile/1` | no | Schema name and version. |
| `id` | text | yes | Profile id: GC-A or GC-B. |
| `name` | text \| map of text to text | yes | Name shown to users. |
| `sizes` | list of SizeClass | yes | Spacecraft sizes the profile serves. |
| `architecture` | `stack` \| `linked_stacks` | yes | stack: one PC/104 stack. linked_stacks: short stacks joined by harness or mapping backplane. |
| `provenance` | Provenance | no | Default provenance of the profile's values. |
| `pins` | map of text to ProfilePin | yes | Core pins of the stack connector. Pins not listed are open and never pass between boards. |
| `default_pin_state` | `open` | no | State of every pin not listed. |
| `link_signals` | list of LinkSignal | no | Signals carried between stacks (linked_stacks only). |
| `electrical` | Electrical | yes | Electrical limits. |
| `bus_rules` | BusRules | yes | Terminator and pull-up counts. |
| `board_pitch` | Parameter | yes | Board-to-board pitch of the stack cage in millimetres. |
| `battery_voltage_class` | Parameter | yes | Battery bus voltage class. |
| `mechanical` | ProfileMechanical | yes | Board outline and hole pattern. |
| `notes` | list of text | no | Remarks. |

#### `ProfilePin`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `function` | SignalFunction | yes | Function of the pin on the backbone. |
| `pass_through` | true/false | no | True when the pin passes between boards. Every pin not listed is open. |
| `note` | text | no | Remark. |

#### `LinkSignal`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `function` | text | yes | Signal or signal group (a SignalFunction name, or a group such as DEBUG_PORT). |
| `description` | text \| map of text to text | no | What it is for. |
| `pins_decided` | true/false | no | True once connector and pins are fixed. |

#### `Electrical`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `pin_current_max` | Value | yes | Current assumed per stack pin in amperes, with its source and confidence. |
| `rails` | map of SignalFunction to Range | no | Voltage range of each backbone rail in volts. |

#### `BusRules`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `can_terminators_per_bus` | integer | yes | Terminators each CAN bus must have. |
| `i2c_pullup_sets_per_bus` | integer | yes | Pull-up sets each I2C bus must have. |

#### `Parameter`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `status` | Decision | yes | decided or undecided. |
| `value` | number \| text | no | The chosen value; null while undecided. |
| `unit` | text | no | Unit of the value. |
| `candidates` | list of number \| text | no | Values under consideration. |

#### `ProfileMechanical`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `outline_mm` | list of number | yes | Board outline [x, y] in millimetres. |
| `hole_pattern` | text | yes | Id of the hole pattern. |
| `holes` | list of Hole | yes | Hole centres. |
| `hole_diameter_mm` | number | yes | Drill diameter. |
| `rod` | text | yes | Rod size of the stack cage. |
| `connector_note` | text | no | Position of the H1/H2 connector. |

#### `Hole`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `x` | number | yes | x in mm from the board corner away from the connector, along the 90.17 mm edge. |
| `y` | number | yes | y in mm from the same corner. |

### Worked example

Extract of `data/profiles/gc-a.yaml`.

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

## Port classes

`data/port_classes.yaml` defines the ten port classes P1 to P10 with English and French names. A port of a part,
a harness entry and a payload contract all name a class from this table. The class ids are also an enumeration
in the code; a test keeps the two in step.

### `gencube.port_classes/1`

#### `PortClassTable`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.port_classes/1` | no | Schema name and version. |
| `provenance` | Provenance | no | Where the class definitions come from. |
| `classes` | map of PortClass to PortClassDef | yes | The ten classes. |

#### `PortClassDef`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | map of text to text | yes | Name by language. |
| `definition` | map of text to text | yes | Electrical definition by language. |
| `platform_port` | map of text to text | yes | What the platform side provides, by language. |
| `signals` | list of SignalFunction | no | Signal functions a port of this class normally carries. |

### Worked example

One class of `data/port_classes.yaml`.

```yaml
schema: gencube.port_classes/1
classes:
  P4:
    name: {en: "TTL UART GNSS port", fr: "Port GNSS à UART TTL"}
    definition: {en: "3.3 V, one or two 3.3 V CMOS UARTs, pulse-per-second output, active antenna feed.", fr: "..."}
    platform_port: {en: "3V3, GND, TX, RX, PPS, reset; PPS routed to the computer and the attitude control unit.", fr: "..."}
    signals: [P3V3, GND, UART_TX, UART_RX, PPS, RESET]
```

## AdapterBuild

An adapter build says how one of the three blanks (`load_board`, `power_system`, `computer`) is built for one
catalogue board: which backbone pins connect to which board pins and through which link, which board pins stay
open, and which pins are brought out to harness connectors by port class. An adapter is open by default and
carries no inhibit function; inhibit lines go by harness.

The stack check proposes a blank per board: `power_system` for categories `eps` and `battery`, `computer` for
`obc`, `load_board` for every other category, `none` for a board that uses core pins only and as the profile
defines them. `proposal_to_build()` turns a proposal into a draft build.

### `gencube.adapter/1`

#### `AdapterBuild`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.adapter/1` | no | Schema name and version. |
| `id` | text | yes | Id of the build file. |
| `blank` | AdapterBlank | yes | Which blank design: load_board, power_system, computer, or none. |
| `target_part` | text | yes | Id of the catalogue part the adapter is built for. |
| `target_options` | map of text to text | no | Option choices of the target part the build assumes. |
| `profile` | text | yes | Backbone profile id. |
| `provenance` | Provenance | no | Default provenance. |
| `mapping` | list of PinMap | no | Connections made, backbone function to board pin. |
| `blocked_pins` | list of text | no | Board pins left open. An adapter carries no inhibit function; inhibit lines go by harness. |
| `harness_breakouts` | list of HarnessBreakout | no | Board pins brought out to harness connectors, by port class. |
| `checks_required` | list of text \| map of text to text | no | Checks to do before the adapter is used. |
| `verification` | Verification | no | Verification status. |

#### `PinMap`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `function` | SignalFunction | yes | Backbone function being carried. |
| `backbone_pin` | text | yes | Pin on the backbone side. |
| `board_pin` | text | yes | Pin on the catalogue board side. |
| `link` | text | no | Id of the solder link or jumper that makes the connection. |

#### `HarnessBreakout`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `port_class` | PortClass | yes | Port class of the breakout. |
| `connector` | text | no | Connector on the adapter. |
| `board_pins` | list of text | no | Board pins brought out. |
| `note` | text | no | Remark. |

#### `Verification`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `status` | VerificationStatus | no | How far the build has been verified. |
| `note` | text | no | Evidence or remark. |

### Worked example

Extract of `catalogue/adapters/spacelab.obdh2.gc-a.yaml`, written from the stack check of `examples/stack_conflict.yaml`.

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

## UnitProtocol

A declarative description of a unit's command and telemetry protocol. Flight software device managers, the
ground database and simulator stubs are generated from it in later phases. A part record points at its protocol
with `protocol: <id>`.

`family` is one of seven protocol families. `framing.style` and each `pattern` come from closed lists; `custom`
names a hand-written hook, so a generator knows where its coverage ends. Commands and telemetry fields may map to
an operation or field of the generic interface of the unit class (`class_op`, `class_field`); anything unmapped
is a vendor extra. A protocol file is tiered like a part record: a command set taken from a vendor document
belongs in `protocols/` of the private store.

### `gencube.protocol/1`

#### `UnitProtocol`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.protocol/1` | no | Schema name and version. |
| `id` | text | yes | Id of the protocol description. |
| `unit_class` | Category | yes | Generic unit class the protocol is mapped to. |
| `family` | ProtocolFamily | no | Protocol family. |
| `summary` | text \| map of text to text | no | One line on the protocol. |
| `provenance` | Provenance | no | Default source, confidence and tier. |
| `transports` | map of text to Transport | no | Alternative transports by name. |
| `framing` | FramingSpec | no | Framing and checksum. |
| `timing` | Timing | no | Timing constraints. |
| `commands` | map of text to Command | no | Commands by name. |
| `telemetry` | map of text to TelemetryItem | no | Telemetry items by name. |
| `patterns` | list of PatternUse | no | Multi-step transactions. |
| `class_interface` | map of text to text | no | Generic class operation to command name, for operations not mapped on a command. |
| `status` | GroupStatus | no | Completeness of the description and what to upload. |
| `notes` | list of text | no | Remarks. |

#### `Transport`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `bus` | BusType | yes | Bus the protocol runs on. |
| `address` | Value | no | I2C address, CAN id or CSP node. |
| `port` | Value | no | CSP port. |
| `speed` | Value | no | Bit rate. |
| `settings` | text | no | UART settings. |
| `option` | text | no | Option-sheet choice of the part that selects this transport, as name=choice. |

#### `FramingSpec`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `style` | Framing | no | Framing from the closed list; custom names a hand-written hook. |
| `checksum` | text | no | Checksum rule. |
| `endian` | `little` \| `big` | no | Byte order of multi-byte fields. |
| `params` | map of text to any | no | Parameters of the framing. |
| `hook` | text | no | Name of the hand-written hook when style is custom. |

#### `Timing`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `min_gap_ms` | number | no | Shortest time between commands. |
| `reply_delay_ms` | number | no | Wait between write and read. |
| `timeout_ms` | number | no | Reply timeout. |
| `retries` | integer | no | Retries before the unit is reported silent. |
| `watchdog_command` | text | no | Command that services the unit's watchdog. |
| `watchdog_period_s` | number | no | Longest time between watchdog services. |

#### `Command`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `code` | list of integer \| text | no | Command bytes, or the text template for an ASCII protocol. |
| `args` | list of DataField | no | Arguments in order. |
| `reply` | list of DataField | no | Reply fields in order. |
| `reply_len` | integer | no | Reply length in bytes. |
| `pattern` | TransactionPattern | no | Transaction pattern of this command. |
| `class_op` | text | no | Operation of the generic class interface this maps to. |
| `description` | text \| map of text to text | no | What the command does. |

#### `DataField`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | text | yes | Field name. |
| `type` | text | no | u8, i16, u32, f32, bytes, string, bitfield... |
| `offset` | integer | no | Byte offset in the reply or argument block. |
| `bits` | list of integer | no | [first, last] bit for a bit field. |
| `unit` | text | no | Engineering unit after conversion. |
| `convert` | Conversion | no | Raw-to-engineering conversion. |
| `class_field` | text | no | Field of the generic class interface this maps to. |
| `description` | text \| map of text to text | no | Meaning of the field. |

#### `Conversion`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `kind` | `none` \| `linear` \| `polynomial` \| `lookup` \| `vendor_curve` | no | Kind of raw-to-engineering conversion. |
| `coefficients` | list of number | no | Coefficients, lowest order first. |
| `table` | map of text to number \| text | no | Lookup table. |
| `curve` | text | no | Name of a vendor curve with per-unit constants. |

#### `TelemetryItem`

Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `request` | list of integer \| text | no | Request bytes or text. |
| `reply_len` | integer | no | Reply length in bytes. |
| `fields` | list of DataField | no | Fields of the reply. |
| `pattern` | TransactionPattern | no | Transaction pattern. |
| `period_s` | number | no | Suggested polling period. |
| `description` | text \| map of text to text | no | What the item reports. |

#### `PatternUse`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `use` | TransactionPattern | yes | Pattern from the closed list. |
| `roles` | map of text to text | no | Command or telemetry name playing each role of the pattern (arm, act, verify...). |
| `hook` | text | no | Hand-written hook when use is custom. |

### Worked example

Extract of `examples/protocol_example.yaml`. The unit and its codes are made up.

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

## MissionProject

The single baseline file of a mission. Budgets, harness data, adapter builds, flight software tables, the test
campaign, the launch package and the draft filings are all generated from it, so nothing about a mission is
kept anywhere else.

- `size` is 1U, 2U, 3U, 6U or 12U; 4U is accepted only with `custom_size: true`.
- `parts` lists the selected catalogue parts. `designator` names an instance; mode tables, harness entries and
  radio links refer to it. A part in a stack has `stack` (the stack name; `main` for GC-A) and `position`
  (1 at the reference end). A part outside the stacks has `slot`.
- `operations.modes` is the mode table. `power_w` gives power per designator (and `payload`) in each mode; a
  part left out takes the load recorded for that mode in its part record.
- `radio_plan` holds frequency-plan placeholders. A frequency stays `null` until it is coordinated.
- `regulatory.route: canada_v1` selects the version 1 route. Filings generated from the file are drafts for the
  regulator to assess.
- `organisation` is a reference to an organisation profile held in the private store. Names, addresses and
  other personal data never go in a mission file.

`gencube validate FILE` checks the file and reports whether the design rests on missing data.
`gencube check stack FILE` runs the stack check on each stack.

### `gencube.mission/1`

#### `MissionProject`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.mission/1` | no | Schema name and version. |
| `id` | text | yes | Mission id. |
| `identity` | MissionIdentity | yes | Name, version and date of the baseline. |
| `language` | `en` \| `fr` | no | Language of generated documents. |
| `size` | SizeClass | yes | Spacecraft size. |
| `custom_size` | true/false | no | Must be true for 4U, which is a custom size. |
| `profile` | text | yes | Backbone profile id (GC-A for 1U to 3U, GC-B for 6U and 12U). |
| `organisation` | text | no | Reference to the organisation profile (a file in the private store); never the details themselves. |
| `orbit` | Orbit | no | Orbit. |
| `launch` | Launch | no | Launch baseline and provider. |
| `payload` | PayloadDefinition | no | Payload definition against a PayloadContract. |
| `parts` | list of SelectedPart | no | Selected parts with options and position. |
| `harness` | list of HarnessChoice | no | Harness choices. |
| `operations` | Operations | no | Operations concept and mode table. |
| `ground_stations` | list of GroundStation | no | Ground stations. |
| `radio_plan` | list of RadioLink | no | Radio links and frequency-plan placeholders. |
| `regulatory` | Regulatory | no | Regulatory route. |
| `notes` | list of text | no | Remarks. |

#### `MissionIdentity`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | text | yes | Mission name. |
| `short_name` | text | no | Short name used in file names. |
| `version` | text | no | Version of this baseline. |
| `date` | text | no | Date of this baseline, YYYY-MM-DD. |
| `description` | text \| map of text to text | no | One paragraph on the mission. |

#### `Orbit`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `type` | `sso` \| `leo_inclined` \| `iss` \| `other` \| `undecided` | no | Orbit family. |
| `altitude_km` | Value | no | Mean altitude. |
| `inclination_deg` | Value | no | Inclination. |
| `ltan` | text | no | Local time of ascending node for a sun-synchronous orbit. |
| `lifetime_years` | Value | no | Planned mission life. |

#### `Launch`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `baseline` | `rideshare_free_flyer` \| `iss_deployment` \| `other` | no | Launch baseline. Version 1 covers the free-flyer rideshare. |
| `provider` | text | no | Launch provider or broker; null until chosen. |
| `deployer` | text | no | Deployer model; null until chosen. |
| `qualification_route` | `fleet` \| `protoflight` \| `undecided` | no | fleet: one qualification unit, acceptance per flight unit. |
| `date` | text | no | Planned launch date or quarter. |

#### `PayloadDefinition`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | text | yes | Payload name. |
| `contract` | text | yes | Id of the PayloadContract the payload is designed against. |
| `part` | text | no | Catalogue part id when the payload is a catalogue part. |
| `description` | text \| map of text to text | no | What the payload does. |
| `mass` | Value | no | Payload mass in grams. |
| `volume_mm` | Value | no | Payload envelope [x, y, z]. |
| `power` | map of text to Value | no | Power drawn per rail in watts. |
| `data_interfaces` | list of PortClass | no | Port classes the payload uses. |
| `thermal_class` | ThermalClass | no | Thermal class the payload needs. |
| `fov_notes` | text \| map of text to text | no | Field-of-view needs. |

#### `SelectedPart`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `designator` | text | yes | Name of this instance in the mission (eps, obc, rw-x). Mode tables and harness entries use it. |
| `part` | text | yes | Catalogue part id. |
| `options` | map of text to text | no | Chosen option-sheet choices, option name to choice name. |
| `stack` | text | no | Stack the part sits in (main for GC-A; a stack name for GC-B). null for a part outside the stacks. |
| `position` | integer | no | Position in the stack, 1 at the reference end. |
| `slot` | text | no | Tray, panel or face for a part outside the stacks. |
| `adapter` | text | no | Id of the AdapterBuild used. |
| `quantity` | integer | no | Number fitted. |
| `note` | text | no | Remark. |

#### `HarnessChoice`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `id` | text | yes | Harness id. |
| `from` | text | yes | Source as designator or designator.port. |
| `to` | text | yes | Destination as designator or designator.port. |
| `port_class` | PortClass | no | Port class of the link. |
| `note` | text | no | Remark. |

#### `Operations`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `concept` | text \| map of text to text | no | Operations concept in a few sentences. |
| `modes` | map of text to Mode | no | Mode table: mode id to its definition and power by unit. |
| `initial_mode` | text | no | Mode after deployment. |

#### `Mode`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | text \| map of text to text | no | Mode name shown to users. |
| `description` | text \| map of text to text | no | What the spacecraft does in the mode. |
| `duty` | Value | no | Fraction of the orbit spent in the mode. |
| `power_w` | map of text to Value | no | Power by designator in this mode, in watts. A part left out takes its recorded load for the mode. |

#### `GroundStation`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `name` | text | yes | Station name. |
| `latitude_deg` | number | no | Latitude. |
| `longitude_deg` | number | no | Longitude. |
| `altitude_m` | number | no | Altitude. |
| `bands` | list of text | no | Bands the station serves. |
| `operator` | text | no | Who runs it. |

#### `RadioLink`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `id` | text | yes | Link id. |
| `radio` | text | no | Designator of the radio. |
| `direction` | `uplink` \| `downlink` \| `both` | yes | Direction. |
| `band` | text | no | Band name (UHF, S, X). |
| `service` | text | no | Radio service applied for. |
| `frequency_mhz` | Value | no | Centre frequency; null until coordinated. |
| `bandwidth_khz` | Value | no | Occupied bandwidth. |
| `status` | `placeholder` \| `requested` \| `coordinated` \| `licensed` | no | State of the assignment. |

#### `Regulatory`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `route` | `canada_v1` \| `other` \| `undecided` | no | canada_v1: ISED, ITU through ISED, RSSSA, debris decision SMSE-009-26, IARU, launch provider package. |
| `amateur_satellite_service` | true/false | no | True when the mission applies in the amateur-satellite service. |
| `remote_sensing` | true/false | no | True when the mission carries a sensor that may need an RSSSA licence. |
| `notes` | list of text | no | Remarks. Filings generated from this file are drafts for the regulator to assess. |

### Worked example

Shortened from `examples/mission_3u.yaml`.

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

## PayloadContract

What the platform offers a payload for one size and profile: envelope, mass, power per rail, data interfaces by
port class, thermal class and field-of-view notes. A mission's payload names the contract it is designed
against. The five contracts in `data/payload_contracts/` hold Phase 0 placeholders, all marked `assumed`; the
analyses replace them with derived values.

### `gencube.payload_contract/1`

#### `PayloadContract`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.payload_contract/1` | no | Schema name and version. |
| `id` | text | yes | Contract id. |
| `size` | SizeClass | yes | Spacecraft size. |
| `profile` | text | yes | Backbone profile id. |
| `provenance` | Provenance | no | Default provenance; assumed until derived by analysis. |
| `volume_mm` | Value | yes | Payload envelope [x, y, z] in millimetres. |
| `mass_max` | Value | yes | Largest payload mass in grams. |
| `power` | map of text to Value | no | Power available per rail (P5V, P3V3, VBAT) in watts, orbit average. |
| `power_peak` | map of text to Value | no | Peak power per rail in watts. |
| `data_interfaces` | list of PortClass | no | Port classes offered to the payload. |
| `thermal_class` | ThermalClass | no | Thermal interface class offered. |
| `fov_notes` | text \| map of text to text | no | Field-of-view and aperture notes. |
| `notes` | list of text | no | Remarks. |

### Worked example

`data/payload_contracts/1u-gc-a.yaml`, shortened.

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

## StackList and the stack check

A bare list of boards in stack order, for `gencube check stack` and `check_stack()`. The check also accepts a
mission file. Options are applied to each board first. A pin marked `optional` counts as connected.

For each of the 104 pins the check gives one state:

| State | Meaning |
|---|---|
| `unused` | no board uses the pin |
| `single` | one board uses it |
| `agree` | the boards that use it carry the same function |
| `agree_class` | same kind of signal, other bus instance (I2C A and B, CAN A and B, ground and analogue ground) |
| `conflict` | power against ground or signal, ground against signal, two supplies that do not match, two outputs on one pin, two different signals; or a board whose voltage range on VBAT, 5 V or 3.3 V does not fit the profile rail |
| `core_violation` | a board uses a core pin of the profile for another function |

On a core pin each board is judged against the profile, and between boards only a second driver is reported.
The check then reports I2C address clashes and CAN node id clashes per bus instance, pull-up sets and terminators
counted against the profile rules, a bus the profile does not carry, and grounding hazards (more than one
hard-tied board, a hard-tied board that is not the power system, an unknown class, an RF unit to record).

A pin recorded as `CAN_A_UNSPEC` (the source names the CAN bus and does not say which line) is reported on a
CAN core pin as "needs confirmation", a warning, and the pin is listed in `confirm_pins` of the board's
proposal. It is never counted as a conflict. I2C-B keeps H1-21 (SCL) and H1-23 (SDA) by owner ruling: a board
that uses either pin for something else gets the core violation and a second line saying that the board goes on
an adapter that leaves the pin open.

Per board it proposes the blank and three pin lists: `mapped_pins` pass straight through (core pins used as the
profile defines them); `blocked_pins` are left open (every other pin the board uses); `hazard_pins` are the
blocked pins that would do harm if they passed. `remapped` proposes a link where the board has a core function
only on a pin away from the profile's position.

The result carries a `completeness` report. When a part of the stack lacks pin tables, electrical limits or
grounding data, the result is marked incomplete and lists what to upload. The command returns 1 when it found
an error, 0 otherwise.

### `gencube.stack/1`

#### `StackList`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `gencube.stack/1` | no | Schema name and version. |
| `profile` | text | yes | Backbone profile id. |
| `description` | text \| map of text to text | no | What the stack is. |
| `boards` | list of StackBoard | yes | Boards in stack order. |

#### `StackBoard`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `part` | text | yes | Catalogue part id. |
| `options` | map of text to text | no | Chosen option-sheet choices. |

### Worked example

`examples/stack_conflict.yaml`: three open-hardware boards. The check reports power against ground on H1-45 and H1-46.

```yaml
schema: gencube.stack/1
profile: GC-A
boards:
  - part: spacelab.obdh2
  - part: acubesat.obc-adcs.v2-5
  - part: libre-space.satnogs-comms.v0-3
    options: {}
```

## Controlled vocabularies

Every list below is closed (`gencube.core.vocab`). A file that uses another word fails validation. Add a word to the
code, to both message catalogues where it is shown to users, and to this document before using it in data.

| Word | Values |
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

Signal functions fall into kinds that the stack check uses: power (`P5V`, `P3V3`, `VBAT`, `P_OTHER`, `SW_OUT`),
ground (`GND`, `AGND`, `CHASSIS`), unconnected (`NC`) and signal (all others). `gencube.core.signals.guess_function`
proposes a function from a vendor signal name for importers; its result is a starting point to review, and a name it
cannot place becomes `OTHER`.
