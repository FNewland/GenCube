# Load paths of the GenCube stack cage

**Status: design description, unbuilt, unverified, not for flight.** Licence: CERN-OHL-P-2.0. Français : [LOAD_PATH.fr.md](LOAD_PATH.fr.md)

Frame used throughout: origin at the board corner away from the stack connector, x along the 90.17 mm edge, y toward the connector edge, z along the rods. The rods stand at (5.08, 5.08), (85.09, 5.08), (8.89, 90.805) and (82.55, 90.805) mm.

## The parts

- **Stack cage.** Four M3 rods of A4-80 stainless steel. On each rod, aluminium spacers (6.0 mm outside, 3.2 mm bore) alternate with board corners. At the proposed 15 mm pitch a spacer between two boards is 13.4 mm long. The lower end of each rod is screwed and thread-locked into the tapped end adapter; the upper end passes through the other end adapter and takes a nut with a locking feature.
- **End adapters.** Two plates, one at each end of the stack. Each carries the four cage holes and the hole pattern of the structure's end frame or rib.
- **Mid-stack tie.** A 2 mm frame that sits between two boards, clamped on the four rods between two shortened spacers. Blocks on its two x sides, outside the board outline, take screws through the structure wall or the GenCube shear panel.
- **Unit tray.** A plate on the four rods that carries a unit which is not a stack board. A tied tray has the same wall blocks as the tie.
- **Panel bracket.** An L bracket between the structure and a panel, with the panel vendor's pattern on one leg.

## Load along the rods (z)

1. A board and its parts accelerate along z. The board bends as a plate and delivers its inertial load to its four corners. The stack connector is not counted as a load path; ISO 17981 asks that a unit not rely on other units to hold itself.
2. At each corner the board is clamped between the spacer below and the spacer above. The load enters the spacer column as a change of compression: more on one side of the board, less on the other.
3. The rod preload keeps every spacer in compression. The preload needed is the board load per corner times the gapping factor; the model gives a largest station mass and a largest stack mass from this condition.
4. The column carries the load to the end adapters. An external axial load splits between rod and spacers by stiffness: about 41 % goes into the rod as extra tension, the rest relieves the spacers.
5. Each end adapter spans from the four rod positions to the structure interface holes, in plate bending. The end frames or ribs pass the load into the side frames and rails.
6. The rails bear on the dispenser: on the rail end faces and pusher plate along z, on the dispenser guide rails across.

The mid-stack tie is thin and bends easily along z. It carries no load in this direction.

## Load across the rods (x and y)

1. A board is stiff in its own plane. Its lateral inertial load goes to the four corner clamps by friction between the board pads and the spacer faces. If a corner slipped, the hole would bear on the rod after about 0.1 mm; the model keeps the load below the friction capacity instead.
2. The four spacer columns deflect together and share the load equally. Each bends as a beam between its supports. A support is an end adapter, a mid-stack tie or a tied tray.
3. The column is a chain of spacers and board corners. It carries bending only through its clamped joints. While the clamp force stays inside the kern of the spacer section (0.96 mm from the axis) the joints stay closed and the column behaves as one beam. A larger moment opens one side of a joint. The criterion of record keeps every joint closed.
4. The boards cannot act as rungs between the columns. A board is tens of times softer in bending than a spacer column is in rotation, so no frame action is credited. The rod alone has about one twelfth of the spacer's bending stiffness and is not counted.
5. At a tie the column reaction passes from the spacer faces into the tie plate at the corner pad, runs a short distance in the plane of the plate to the wall block, and leaves through the M3 screw into the structure wall. The wall carries it to the rails as shear.
6. At an end adapter the reaction passes into the plate and through the interface screws in shear.

Between ties, bending of the columns sets both the first lateral mode of the stack and the joint margin. `docs/hardware/mechanical/ENVELOPE_TABLE.md` gives the largest mass per span.

## What each adapter part carries

| Part | Carries | Does not carry |
|---|---|---|
| Rod | Preload in tension; a share of the axial load | Bending (the spacer column does) |
| Spacer | Preload in compression; axial load; column bending | Tension: a joint opens first |
| End adapter | All axial load; lateral reaction of the end spans | - |
| Mid-stack tie | Lateral reaction of the two spans it separates; heat from the corners to the wall | Axial load |
| Unit tray | The unit's inertial load to the four rods, in plate bending; a tied tray also its lateral load to the wall | Axial load to the wall |
| Panel bracket | Panel inertial load and the panel end of a thermal path | Stack loads |

## Bonding path

The rails are hard anodised where they touch the dispenser (CubeSat Design Specification 2.2.13), so the spacecraft is not bonded to the launcher through them. Inside, the bond runs through conversion-coated faying surfaces (MIL-DTL-5541 Class 3): spacer to end adapter and tie, tie block to wall, end adapter to end frame. No anodised washer may sit in this chain. Goals from research note 11: 2.5 mΩ per joint and 20 mΩ from any structure point to the ground reference point.

The spacers are conductive, so they connect the mounting holes of every board to each other and to the structure. Boards whose holes are tied to 0 V through a resistor and capacitor, or not at all, are accepted as delivered. A board whose holes are hard-tied to 0 V needs insulating shoulder washers at its four corners unless it is the board that holds the ground reference point. The washers change the clamp stiffness and the friction; that case is outside the present envelope.

The bonding resistance of each joint is a measurement to make on first hardware.

## Thermal path

Class T0 (stack path): heat leaves a board through its four corners into the spacers and along the columns to the end adapters. Published joint conductances for a board on four standoffs run from 0.05 to 1.04 W/K, and contacts dominate.

Class T1: the mid-stack tie doubles as the T1 bracket of the boards next to it. Heat runs from the board corner through the short spacer (7.2 mm below the tie, 4.2 mm above), into the tie plate, along about 12 mm of plate to the wall block and through the screw joint into the wall. The estimate is 0.04 W/K with the measured spacer joint and 0.22 W/K with handbook screw joints, which is 0.8 to 4.4 W at a 20 K rise. The 4 W class capacity is reached only at the high end. The stack joint conductance of the chosen spacer, plating and torque must be measured in vacuum before the tie is counted as a T1 path.

A panel bracket offers a 2.6 cm² pad to the panel for a strap or bracket path to a radiating face.
