# Stack structural model

**Status: analysis of an unbuilt design. Unverified, not for flight.** No part has been made or tested; every number below is a calculation. Français : [STRUCTURAL_MODEL.fr.md](STRUCTURAL_MODEL.fr.md)

Code: `src/gencube/mech/` (`board.py`, `beam.py`, `loads.py`, `stack.py`, `envelope.py`, `thermal.py`). Inputs: `data/mech/`. Tests: `tests/mech/`. Confidence words are those of the core schema: confirmed, second_hand, derived, assumed, unknown.

## 1. Loads and factors

| Input | Value | Confidence and source |
|---|---|---|
| Random vibration | Composite qualification spectrum: 0.057 g²/Hz at 20 Hz, 0.16 from 50 to 800 Hz, 0.056 from 1350 to 2000 Hz; 14.5 g rms, computed from the breakpoints in `data/providers/platform-envelope.yaml` and stated to one decimal | derived; research note 03, section 4.6 (stated there as about 14.6) |
| Quasi-static | 21.3 g in any axis | derived; 17 g (SpaceX, dispenser assembly) times 1.25. Applying it at CubeSat level is an assumption of note 03 |
| Random response | Miles' equation at the first mode, three sigma | method |
| Combination | Quasi-static plus three-sigma random, added | assumed; a root-sum-square is 10 to 20 % lower |
| Q of the stack lateral mode | 15 | assumed; a mock 1U measured 10.5 to 18.4 (second hand). To measure |
| Q of a populated board | 29 | second_hand; Cal Poly 2010 |
| Factor of safety, yield | 1.1 | confirmed; ECSS-E-HB-32-23A Rev.1, satellite joint factors, as recorded in research note 10 |
| Factor of safety, ultimate | 1.25 | confirmed; same source |
| Factor on gapping and on slip | 1.1 | assumed; no sourced value was read. The loads are already at qualification level |
| Target first lateral mode of the stack, and of a loaded tray | 150 Hz | assumed; 30 % above the 115 Hz asked of a loaded deployer |

The J-SSOD factors (1.5 yield, 2.0 ultimate) are recorded for the later ISS variant and are not used here.

## 2. Board first mode

Model: thin plate with free edges, 90.17 x 95.89 x 1.6 mm, held at the four real hole positions, which are not symmetric. Solved by the Ritz method with Legendre polynomials. FR-4 in-plane modulus 22 GPa (range 17 to 26), density 1850 kg/m³, both assumed. Mass above the bare laminate (25.6 g) is spread evenly.

Two idealised supports bracket the real one. Point supports leave the pad free to rotate (lower bound). Clamped pads hold the board over the 6 mm spacer footprint (upper estimate; it converges slowly from above with polynomial degree).

| Board mass | Point supports | Clamped pads | Full bracket with the modulus range |
|---|---|---|---|
| 25.6 g (bare) | 292 Hz | 557 Hz | 257 to 605 Hz |
| 60 g | 191 Hz | 364 Hz | 168 to 395 Hz |
| 100 g | 148 Hz | 282 Hz | 130 to 306 Hz |
| 150 g | 121 Hz | 230 Hz | 106 to 250 Hz |
| 250 g | 93 Hz | 178 Hz | 82 to 194 Hz |

Comparison with research note 10: the published range for PC/104 boards is 270 to 500 Hz. A bare board on four screws measured 397.5 Hz, inside the computed 292 to 557 Hz. A populated board measured about 270 Hz; the model reaches that only up to about 100 g with clamped pads. Above about 150 g the whole computed bracket lies below the published range. The model leaves out the stack connector, the stiffness of components and the neighbouring boards, all of which raise the mode, so for heavy boards it is a low estimate. Ask the board maker for the measured mode.

At the point-support mode, the three-sigma deflection of a 100 g board under the qualification spectrum is about 1.1 mm. Steinberg's allowable for a 25 mm part at board centre is 0.31 mm (a rough rule for 20 million cycles). Heavy or long parts near the centre need staking or a fifth support, as note 10 already concludes.

Checks: a square plate on four corner points gives 188.96 Hz against 189.21 Hz from the closed form with Leissa's parameter 7.12 (0.13 %). Frequency scales with the inverse root of mass and the root of modulus to six digits. Results at polynomial degree 7 and 11 agree within 1 % for point supports.

## 3. Rod-and-spacer stack as a beam-column between ties

### Model

Four columns at the hole positions. A column is a chain of aluminium spacers (6.0 x 3.2 mm, section 20.2 mm², second moment 58.5 mm⁴) and board corners, clamped by an M3 rod. The boards are stiff in their plane, so the columns deflect together and share a lateral load equally. The boards are far too soft out of plane to act as rungs, and the stack connectors are not counted, so no frame action is credited. Between two supports each column is a pinned beam; clamped ends are available as the optimistic bound (`Cage(ends="fixed")`).

Bending stiffness of one column: spacer and board laminate in series over one pitch, 2.22 N·m² against 4.03 N·m² for the spacer alone. The through-thickness modulus of FR-4 (8 GPa) is assumed. A `joint_stiffness_factor` multiplies the result; it is 1.0 until the real joint stiffness is measured. The beam is solved by finite elements with lumped station masses and the line mass of the cage (0.39 kg/m). A net axial compression lowers the stiffness in the usual beam-column way. The rod preload itself is balanced inside the column and does not.

A column carries bending through its clamped joints only. A joint stays closed while the moment is below the preload times the kern radius of the annulus, (ro² + ri²) / (4 ro) = 0.963 mm.

### Preload budget (15 mm pitch, 1U stack of six boards)

| Item | Value | Confidence |
|---|---|---|
| Rod nut torque | 1.0 N·m (proposal) | assumed |
| Nut factor K in T = K d F | 0.2 | assumed; the ECSS M4 row gives 0.143, so 0.2 is the low-preload side. To measure |
| Nominal preload | 1667 N, 55 % of the A4-80 yield load | derived |
| Scatter | ± 35 % (torque control, dry) | confirmed; NASA-STD-5020B |
| Settling loss | about 200 N (3 µm at each of 14 interfaces) | assumed. To measure |
| Preload at launch | 886 to 2250 N | derived |
| Change over ± 60 K | ± 295 N (aluminium and laminate against steel) | derived from assumed expansion coefficients |
| Preload on orbit | 590 to 2545 N | derived |

### Bolt and thread checks with the torque values of research note 10

| Case | Rod yield | Rod ultimate | Nut thread | Spacer yield |
|---|---|---|---|---|
| 1.0 N·m, A4-80 rod | +0.22 | +0.43 | +1.37 | +0.96 |
| 1.0 N·m, A2-70 rod | -0.09 | +0.25 | +1.08 | +0.96 |
| 1.22 N·m (GomSpace M3 value), A4-80 rod | 0.00 | +0.17 | +0.95 | +0.61 |
| 1.22 N·m, A2-70 rod | -0.25 | +0.03 | +0.70 | +0.61 |

Findings. The GomSpace M3 torque of 1.22 N·m leaves no yield margin on an A4-80 rod once dry scatter is applied, and a negative one on A2-70 (the 304 grade GomSpace uses for its rods; GomSpace gives that torque for structure screws). The proposal is 1.0 N·m, at the low end of the GomSpace range of 0.98 to 1.47, on A4-80 rod ordered with a certificate. Threaded rod is often sold in class 50, which would yield. With the hot-case preload the A4-80 yield margin at 1.0 N·m is still positive. An M3 screw at 1.22 N·m into 3.6 mm of 6061-T6 thread (the tie block) has a thread margin of +0.38; a rod at 1.0 N·m into the 3 mm tapped end adapter has +0.40. The bearing stress under a spacer on the board is 111 MPa at the largest preload. No allowable for the laminate under a sustained clamp was read, so preload retention is a first-hardware measurement.

Locking: every rod end needs one locking feature that does not depend on preload (NASA-STD-5020B). Material strengths are handbook values marked assumed in `data/mech/materials.yaml`.

### Lateral response of a span

For a span the model gives the first mode, the design acceleration at that mode, the bending moment per column, the preload needed to keep the joints closed and the margins. Example, a conventional 1U stack with no tie, five 100 g boards over 74.6 mm: first mode 317 Hz, design acceleration 125 g (34.6 g rms), column moment 1.56 N·m, preload needed 1780 N. The joint margin is -0.51 at the smallest preload and -0.06 at the nominal one.

So the model places an ordinary untied stack at the edge of one-sided joint opening under the composite qualification spectrum when preload is nominal, and beyond it when the preload budget is taken at its low end. Stacks of this kind pass qualification tests in practice. The difference lies in the conservative choices listed in section 6, not in a claim that such stacks fail.

Checks: uniform pinned and clamped beams, a central mass, static moments and deflection, and the buckling reduction all match their closed forms to 1e-4 or better. Miles' equation matches the numerically integrated response of an oscillator to the real spectrum within 2 % on the plateau. The grms of each spectrum by closed-form segments matches trapezoid integration and the stated values.

## 4. The pre-analysed envelope

The table is in [ENVELOPE_TABLE.md](ENVELOPE_TABLE.md) and in `data/mech/stack_envelope.yaml`. For band GC-A at 15 mm pitch:

| Boards between ties | Span | No gapping: per board | No gapping: all at mid-span | Partial opening: per board | Partial opening: all at mid-span |
|---:|---:|---:|---:|---:|---:|
| 2 | 30 mm | 267 g | 267 g | 449 g | 449 g |
| 3 | 45 mm | 91 g | 148 g | 180 g | 309 g |
| 4 | 60 mm | 57 g | 114 g | 133 g | 268 g |
| 5 | 75 mm | 38 g | 99 g | 90 g | 237 g |
| 6 | 90 mm | 29 g | 87 g | 71 g | 213 g |

Largest single station: 707 g, set by slip of the clamped corners at the worst lateral acceleration (186 g at 800 Hz); a heavier unit goes on a tied tray. Largest stack mass between the end adapters from the axial case: 5.06 kg, which never governs. Band GC-B (short stacks in 6U and 12U bays) uses the same cage and has almost the same numbers.

Two joint criteria are tabulated.

- **No gapping** (criterion of record): every joint stays closed at the smallest launch preload under the design load times 1.1. Allowable column moment 0.85 N·m.
- **Partial opening** (not of record): one side of a joint may open. The peak contact stress, from the equilibrium of a section that carries no tension, stays under the yield allowable at both preload extremes, and the resultant stays within 0.6 of the spacer radius (an assumed cap). Allowable column moment 1.60 N·m.

In plain terms the table of record asks for a tie every two boards for boards up to about 265 g, or every three boards up to about 90 g. The relaxed criterion allows three boards of 180 g or four of 130 g. The first lateral mode is far above the 150 Hz target in every short span; the joint governs, not the frequency.

Checks: the tabulated mass has positive margins at 98 % and negative at 102 % in the direct analysis; limits fall as the span grows; the table on disk matches the code.

## 5. The lookup

`check_stack` takes station heights and masses, the stack length and any ties already present. For each span it computes, in closed form: a lower bound of the first mode (Dunkerley), an upper bound (Rayleigh with the static shape), the largest design acceleration between the two, and the largest column moment by statics. It compares the moment with the allowable of the table and the lower-bound frequency with the target. It also reports the equivalent mid-span mass next to the tabulated limit.

Where a span fails it proposes ties, each half a pitch above a board (the tie sits in the gap between two boards), choosing the highest position that makes the lower part pass. A station heavier than the station limit, or one that no tie position can rescue, is moved to a tied tray. A stack longer than the size allows, or heavier than the axial limit, is flagged. A station without a recorded mass makes the result incomplete.

Checks: for a mass at mid-span the lookup reproduces the finite-element table within 8 %, on the safe side. Over 120 random spans the lookup never passes a span that the direct finite-element analysis fails, its frequency bounds contain the finite-element value, and its moment is never smaller.

## 6. Why the envelope is conservative

Each of these makes the table smaller, and each is a choice to revisit with test data:

1. Smallest preload: nominal less 35 % scatter less settling.
2. Full qualification spectrum with Q = 15 at the stack mode, three sigma, added to 21.3 g.
3. Pinned ends at every support.
4. No help from the stack connectors or from board bending.
5. Joint softening by the laminate, with the through-thickness modulus assumed.
6. No one-sided opening of any joint.

## 7. Thermal conductance of the tie as a T1 bracket

Per board corner, in series: board-to-spacer joint, 7.2 mm of spacer (0.47 W/K), spacer-to-tie joint, 12 mm of tie plate 8 x 2 mm (0.22 W/K), block-to-wall screw joint. Four corners in parallel.

| Case | Conductance | Power at a 20 K rise |
|---|---|---|
| Measured spacer joint (0.0125 W/K per spacer, TU Delft, second hand) and thin-surface screw joint | 0.042 W/K | 0.8 W |
| Handbook screw value at every joint (0.26 W/K, M3 taken as 4-40) | 0.22 W/K | 4.4 W |
| Conduction alone, perfect joints (limiting case) | 0.61 W/K | 12 W |

The class T1 capacity of 4 W in research note 11 is reached only at the high end. Checks: the method reproduces the bracket of note 11 (0.137 W/K) and the spacer value of the note (0.226 W/K for 15 mm); joints only ever lower the result.

## 8. Measurements to make on first hardware

1. **Stack joint conductance** in vacuum for the chosen spacer, plating and torque. It decides whether the tie counts as a T1 path and sets the T0 capacity.
2. **Stack joint stiffness**: bending stiffness of a clamped spacer-and-board column, to replace `joint_stiffness_factor = 1.0` and the assumed laminate modulus.
3. Nut factor and preload scatter for the chosen rod, nut and locking method; preload retention after settling and after thermal cycling.
4. Q and first lateral mode of a loaded stack with and without a tie, by low-level sine sweep; end fixity at the end adapters.
5. Onset of joint opening against lateral load, to decide whether the partial-opening columns can become the table of record.
6. Free depth of the ESQ socket (see the pitch document) and the two adapter connector body heights.
7. Bonding resistance of each joint in the bond path.
8. Mass of every machined part.

## 9. Not modelled

Shock; fatigue; the structure itself (ribs, frames, rails) and the dispenser; sine vibration as a separate case (5 g to 125 Hz is below the loads used); strength of the tie plate, tray and end adapter under their reactions (sizes were chosen by judgement, and only the tray's first mode is computed); boards on insulating shoulder washers; thermal distortion.
