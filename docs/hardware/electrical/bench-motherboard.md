# Test-bench motherboard `gc-bench-mb`: requirements and design

Status: **unbuilt, unverified, not for flight**. A bench tool on paper; it never goes into a spacecraft. Source of truth: `hardware/electrical/boards/gc-bench-mb.yaml`. Licence: CERN-OHL-P-2.0.

## Purpose

Boards from different makers put different signals on the same stack pins. The bench gives each board a full H1/H2 header of its own, with nothing shared by default, so that a board can be measured, powered alone with a current limit, and then joined to the GC-A core one line at a time. A pin map proven on the bench becomes the adapter build file of that board.

## Requirements

| Id | Requirement | How the design answers | Check |
|---|---|---|---|
| B-01 | Six slots, each a complete 2 x 52 pin H1/H2 socket on the profile's hole pattern | `JS1` to `JS6`, through-hole sockets; four isolated M3 standoff pads per slot | `mechanical` |
| B-02 | Slots share nothing with the links removed | no copper between slots; every connection to the backbone goes through a removable link | `slot_isolation` |
| B-03 | The GC-A core is bussed between slots through removable links | sixteen links `CJn.<pin>` per slot, one per core pin, open as delivered | `bench_core_bus`, `bench_default_isolated` |
| B-04 | Every pin of every slot reaches a patch field | `PFn`: 104 posts per slot, one per pin, core pins included | `non_core_open` |
| B-05 | Any pin can be patched to a backbone function or to a breakout | backbone posts `PBB` (CAN A and B, I2C A and B, shutdown, 0 V); sixteen breakout channels `PBK` to terminals `JBK` | netlist |
| B-06 | Per slot, a current-limited switch and current sense on VBAT, 5 V and 3.3 V | `Un_VBAT`, `Un_P5V`, `Un_P3V3` with sense resistors `RSn_*` and a three-channel monitor `Un_MON` | `power_pin_current`, tests |
| B-07 | A patch lead cannot reach an unlimited supply | supply rails are absent from `PBB`; the only supply posts are `PRn`, behind the slot's own switches | test `test_bench_slots` |
| B-08 | Bus test points | `TPB`: every bus line, the three rails, three 0 V loops, chassis | netlist |
| B-09 | Two selectable terminators per CAN bus, one selectable pull-up set per I2C bus | `RT_A1`, `RT_A2`, `RT_B1`, `RT_B2`; `RP_A_*`, `RP_B_*`; each behind links, off as delivered | `bus_rules` |
| B-10 | One ground reference point with a chassis strap | link `GRP` between 0 V and chassis, stud `J_GRP`; no other path | `ground_reference` |
| B-11 | Slot mounting holes float until the board has been measured | per slot: hole net `Sn_MH`, test point, a direct link `MHLn` and an RC tie `MHRn` to chassis, both open as delivered | `ground_reference` |
| B-12 | Bench inhibit switches are wired by harness only | switches `SW_RBF`, `SW_SEP1`, `SW_SEP2` reach connector `J_INH` and nothing else: no slot pin, no patch post, no link | `no_inhibit_routing` |
| B-13 | No single link fitted in error joins two supply nets | no link joins two different rails; rail selection is by patch lead from limited posts only | `single_link_power_short`, `two_link_rule` |
| B-14 | Serves both profiles | the slots carry the common stack pins; CAN B and the shutdown line of GC-B exist as patch-only backbone nets | checks run against GC-A and GC-B |

## Design description

**Slots.** Each slot is a pair of 2 x 26 through-hole sockets at the profile position (H1-1 at x = 13.97 mm, y = 83.185 mm from the slot origin; 2.54 mm pitch; H2 nearest the edge). The slot origins are on a 125 mm by 160 mm grid on a 395 mm by 330 mm board, three slots by two. The patch field of a slot repeats the pin arrangement 20.32 mm beyond the socket, so post and pin are one short straight track.

**Core links.** Signal core pins go through a link to the backbone net. Rail pins go through a link to the slot's own rail, which sits behind the slot switch. Ground pins go through links to 0 V. With all sixteen links out, the slot is electrically alone, grounds included, which is what the first measurements need.

**Supply path.** Bench supply terminals, then fuse, reverse-polarity block and a clamp, then a feed link per backbone rail (`FEED.*`, open as delivered). From the backbone rail to a slot: supply switch with adjustable limit, over-voltage lockout and reverse-current blocking, then a 10 milliohm sense resistor. A slot that feeds a rail (a power system under test) uses the bypass link `SRCn.<rail>`; that slot is then outside its own limit, and the other slots stay limited.

**Monitors.** One three-channel monitor per slot on a monitor bus that is separate from the spacecraft buses and is powered by the bench host through `J_MON`.

**Grounding.** 0 V meets chassis only at `GRP`. Lifting `GRP` allows the isolation measurement of a mounted configuration. Slot standoffs are isolated pads so that a board whose holes are tied hard to its 0 V does not create a second path.

**Inhibits.** The three switches stand for a remove-before-flight pin and two separation switches. Their poles appear on `J_INH`. A harness takes them to the switch connector of the power system under test. The bench has no copper from them to anything else, and the checker refuses a description that adds any.

## Hazards and answers

| Hazard (research notes 10 and 11) | Answer on the bench |
|---|---|
| Battery bus class on the battery pins | battery pins connect only through slot links; switch lockout set to the class of the profile; limit of 3 A |
| Supply rails on user pins | every non-core pin open; a rail reaches one only by a lead from limited posts |
| 3.3 V and 5 V logic | measured before a line is patched to a bus (procedure) |
| I2C pull-ups | one selectable set per bus, to 3.3 V; pull-ups found on boards are counted first |
| I2C multi-master | not a hardware matter; no answer here |
| CAN termination | two selectable split terminators per bus; 60 ohm check with power off |
| UART direction | lines patched singly, straight or crossed |
| Launch inhibits | harness only, by construction |
| Back-powering | reverse-blocking switch per rail; signal links removable per pin |
| Extra ground pins | open like every non-core pin; core grounds through links |
| Charge input | open like every non-core pin |
| Mounting-hole ground | isolated pads, measured, then tied by choice |
| Over-current, reverse polarity, ESD | slot switch and monitor; input fuse and block; bus clamps and a wrist-strap jack |

## Open questions

- The socket's catalogue insertion depth is 3.68 to 6.35 mm. A board with long tails enters deeper; the slot needs a spacer height or a taller socket style, to be set from measured boards.
- Supply switch: variant (latch-off or retry), limit and lockout resistors per rail and per battery class. Not yet in the netlist.
- Six monitors on a part with four addresses: two monitor buses or a multiplexer.
- Part numbers for shunts, heavy links, clamps, terminals and switches.
- Board size (395 mm by 330 mm, four layers) against the maker's panel limits.
