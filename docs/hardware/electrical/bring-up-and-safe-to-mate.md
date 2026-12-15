# Bring-up and safe-to-mate procedures

Status: **unbuilt, unverified, not for flight**. These procedures were written with the designs and have never been run on hardware. Treat every threshold marked "working value" as a starting point to be reviewed by the person responsible for the bench. They do not replace the maker's handling instructions for a board, or a laboratory's own safety rules.

## 1. Before anything is mated

1. Wear a grounded wrist strap (jack `J_ESD`) and work on a dissipative mat bonded to the chassis stud `J_GRP`.
2. Read the part record of the board: `gencube data status --part ID`. Note which data groups are missing. A board whose pin table is missing or partial is measured pin by pin in step 3 before it sees any supply.
3. Inspect the board: connector type and tail length under the board (a tail longer than 6.35 mm needs the slot spacer set for it), option links or solder bridges fitted, damage. Photograph both faces.
4. Record the serial number and the option choices on the record sheet (section 8).

## 2. Unpowered measurements on the board alone

Use a multimeter whose resistance range applies less than 1 V, so that no protection diode conducts. The board lies on the mat, connected to nothing.

| # | Measure | Between | Record | Reading tells |
|---|---|---|---|---|
| M1 | Resistance, then capacitance | each mounting hole and the board's 0 V (H2-29) | ohms, nanofarads | grounding class: under 1 ohm, tied hard; 100 kilohm or more with capacitance, soft tie; over range with no capacitance, isolated. Working values, from the class definitions of research note 11. Anything else is recorded as unknown and discussed before mounting |
| M2 | Resistance | H2-29 and each of H2-30, H2-31, H2-32 | ohms | which core ground pins are one net. H2-31 is a separate analogue ground on some boards |
| M3 | Resistance | 0 V and every one of the 104 pins | ohms | further ground pins (under 1 ohm); compare with the pin table |
| M4 | Resistance | the two pins of each rail (H2-25/26, H2-27/28, H2-45/46) | ohms | whether the board joins the pair |
| M5 | Resistance | I2C pins (H1-41, H1-43, H1-21, H1-23) and the board's 3.3 V and 5 V pins | ohms | pull-ups fitted on the board, and to which rail |
| M6 | Resistance | H1-1 and H1-3 | ohms | about 120 ohm: a CAN terminator is fitted on the board |
| M7 | Resistance | each rail pin and 0 V, both polarities | ohms | a short or a reversed protection part |

Enter M1 as the grounding class of the part, M5 and M6 as pull-ups and terminator fitted. Where a reading disagrees with the part record, stop: the record or the board option is wrong.

## 3. Bench preparation

1. Every slot link out. Feed links `FEED.*` out. Terminator and pull-up links out. `MHL` and `MHR` links out. Supply switches off. Link `GRP` fitted.
2. With nothing mounted, check with the meter: each slot pin open to its neighbours on a sample of pins; 0 V to chassis under 1 ohm; with `GRP` lifted, 0 V to chassis open; refit `GRP`.
3. Connect the bench supplies with their own current limits set. Fit the feed links. Check the three backbone rails at `TPB` against the profile: battery 6.0 to 8.4 V for GC-A, 5 V and 3.3 V within the profile's assumed 5 %.
4. Set the limit of each slot switch to the board's stated maximum plus a margin, never above the stated loads of the bench (3 A battery, 2 A on 5 V and on 3.3 V).

## 4. Mounting one board and first power-on

One board at a time. The slot's links are still out.

1. Mount the board on the slot standoffs. Measure hole net `Sn_MH` to 0 V of the board through the patch field: it must repeat M1. Leave `MHLn` and `MHRn` out unless the mission's grounding scheme says otherwise; then fit the RC tie, and the direct tie only for the one board that carries the ground reference point.
2. Fit the ground links of the slot: `CJn.H2-29`, `H2-30`, `H2-32`, and `H2-31` only if M2 showed it on the same net.
3. A board that takes its supply from the backbone: with the slot switch off, fit the two links of one rail. Switch that rail on. Read current and voltage from the slot monitor. Expect the board's stated idle current. A current at the limit means switch off and investigate. Repeat for the next rail. Battery last.
4. A board that feeds the rails (a power system): do not fit its rail links yet. Power it as its maker instructs (battery or simulator on its own connector, inhibit harness on `J_INH` if it has switch inputs). Measure its output pins at the patch field. Compare the battery pins with the profile's class. Only a board whose outputs match the profile gets its rail links; then use the `SRCn` links and remove the matching `FEED` link, so that two sources never share a rail.
5. With the board powered, measure every one of the 104 patch posts to 0 V and record the voltage. A voltage on a non-core pin is a supply or a driven signal there; it must agree with the pin table. This list is the input to the board's adapter build file.
6. Switch off. Leave the board mounted.

## 5. Joining the buses

1. I2C: count the pull-up sets found in M5 over all mounted boards. The profile wants one set per bus. If none is on a board, fit the bench set (`PU.A.*` or `PU.B.*`). If more than one is on boards, compute the parallel value before going on; research note 11 gives 967 ohm as the lowest value at 3.3 V.
2. Fit the two I2C links of each board. With power on, both lines idle high at the pull-up rail.
3. CAN: with power off, fit the CAN links of the boards and bench terminators until H to L at `TPB` reads about 60 ohm: two terminators in all, counting those found in M6.
4. Any other line (UART, pulse per second, enables): patch one lead at a time from the patch field, with both boards off; power on; check levels before adding the next lead.

## 6. A built adapter blank

Before a built blank meets any board:

1. Run `python -m gencube.hw build BUILD.yaml` with the part record. Build only a file that returns no error and is not marked incomplete.
2. After soldering, continuity test from the report: every position under "fit" closed, every position under "remove" open, every upper pin on the net the report gives. Then each rail to each other rail and to 0 V: open. Then every inhibit pin of the board, on the upper connector: open to everything.
3. Mount the blank alone on a bench slot with the core links fitted. Power the slot. The upper connector must show the core voltages on the core pins and on the mapped pins, and nothing elsewhere.
4. Mount the board on the blank and repeat section 4 from step 3.

## 7. Inhibit switches

The three bench switches reach `J_INH` and nothing else. Wire them to the power system under test with a harness made for that power system, following its maker's switch diagram. Never patch a switch terminal of a board into the patch field or the backbone. Test: with all three switches open, the power system's outputs are off.

## 8. Record sheet

| Item | Value |
|---|---|
| Part id, serial number, option choices | |
| M1 per hole: ohms, nanofarads; class assigned | |
| M2 to M7 | |
| Slot, switch limits set | |
| Idle current per rail at first power-on | |
| Voltage of each of the 104 pins, board powered | |
| Pull-up sets and terminators on the bus after joining | |
| Deviations from the part record | |
| Name, date | |
