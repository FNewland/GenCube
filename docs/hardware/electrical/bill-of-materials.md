# Bills of materials with candidate parts

Status: **unbuilt, unverified, not for flight**. No part below has been bought, fitted or tested. A part marked `confirmed` had the listed values read on the maker's page named in the last table; a part marked `to be confirmed` is a proposal. Machine-readable copies: `hardware/electrical/generated/<board>/<board>.bom.csv`; library: `hardware/electrical/parts/candidates.yaml`. Regenerate with `python -m gencube.hw generate`.

Positions counts places on the board. To buy is zero for a solder-jumper position, which needs no part.

## `gc-bench-mb`

| Part key | Positions | To buy | Maker and candidate number | Status |
|---|---|---|---|---|
| `bench_terminal_16` | 1 | 1 | generic | to be confirmed |
| `bench_terminal_2` | 3 | 3 | generic | to be confirmed |
| `bond_stud_m4` | 1 | 1 | generic | to be confirmed |
| `can_split_terminator` | 4 | 4 | generic | to be confirmed |
| `current_monitor_3ch` | 6 | 6 | Texas Instruments INA3221 | confirmed |
| `efuse` | 18 | 18 | Texas Instruments TPS25947 | confirmed |
| `esd_can` | 2 | 2 | generic | to be confirmed |
| `esd_jack` | 1 | 1 | generic | to be confirmed |
| `fuse_holder` | 3 | 3 | generic | to be confirmed |
| `harness_6` | 2 | 2 | Harwin Gecko G125 series, 6 way (order code to be chosen) | to be confirmed |
| `heavy_link` | 22 | 22 | generic | to be confirmed |
| `patch_header` | 8 | 8 | Samtec TSW-1xx-07-L-S | to be confirmed |
| `patch_header_4x26` | 6 | 12 | Samtec TSW-126-07-L-D | to be confirmed |
| `rc_tie` | 6 | 6 | generic | to be confirmed |
| `res_pullup` | 4 | 4 | generic | to be confirmed |
| `reverse_block` | 3 | 3 | generic | to be confirmed |
| `shunt_jumper` | 120 | 120 | generic | to be confirmed |
| `shunt_resistor` | 18 | 18 | generic | to be confirmed |
| `stack_socket_tht` | 6 | 12 | Samtec ESQ-126-37-G-D | confirmed |
| `standoff_m3` | 6 | 24 | generic | to be confirmed |
| `test_point` | 1 | 1 | generic | to be confirmed |
| `toggle_switch` | 3 | 3 | generic | to be confirmed |
| `tvs_rail` | 3 | 3 | generic | to be confirmed |

## `gc-blank-load`

| Part key | Positions | To buy | Maker and candidate number | Status |
|---|---|---|---|---|
| `can_split_terminator` | 1 | 1 | generic | to be confirmed |
| `harness_6` | 3 | 3 | Harwin Gecko G125 series, 6 way (order code to be chosen) | to be confirmed |
| `harness_8` | 1 | 1 | Harwin Gecko G125 series, 8 way (order code to be chosen) | to be confirmed |
| `link_power_closed` | 14 | 14 | generic | to be confirmed |
| `sj_closed` | 6 | 6 | generic | to be confirmed |
| `sj_open` | 1835 | 0 | generic | to be confirmed |
| `stack_header_smt` | 1 | 2 | Samtec TSM-126-01-L-DV | to be confirmed |
| `stack_socket_smt` | 1 | 2 | Samtec SSM-126-L-DV | to be confirmed |

## `gc-blank-power`

| Part key | Positions | To buy | Maker and candidate number | Status |
|---|---|---|---|---|
| `can_split_terminator` | 1 | 1 | generic | to be confirmed |
| `harness_6` | 2 | 2 | Harwin Gecko G125 series, 6 way (order code to be chosen) | to be confirmed |
| `harness_power_4` | 2 | 2 | Harwin Gecko G125 series, 4 way (order code to be chosen) | to be confirmed |
| `link_power_closed` | 14 | 14 | generic | to be confirmed |
| `sj_closed` | 6 | 6 | generic | to be confirmed |
| `sj_open` | 887 | 0 | generic | to be confirmed |
| `sj_open_wide` | 1808 | 0 | generic | to be confirmed |
| `stack_header_smt` | 1 | 2 | Samtec TSM-126-01-L-DV | to be confirmed |
| `stack_socket_smt` | 1 | 2 | Samtec SSM-126-L-DV | to be confirmed |

## `gc-blank-computer`

| Part key | Positions | To buy | Maker and candidate number | Status |
|---|---|---|---|---|
| `can_split_terminator` | 1 | 1 | generic | to be confirmed |
| `harness_6` | 2 | 2 | Harwin Gecko G125 series, 6 way (order code to be chosen) | to be confirmed |
| `harness_8` | 2 | 2 | Harwin Gecko G125 series, 8 way (order code to be chosen) | to be confirmed |
| `link_power_closed` | 14 | 14 | generic | to be confirmed |
| `sj_closed` | 6 | 6 | generic | to be confirmed |
| `sj_open` | 1863 | 0 | generic | to be confirmed |
| `stack_header_smt` | 1 | 2 | Samtec TSM-126-01-L-DV | to be confirmed |
| `stack_socket_smt` | 1 | 2 | Samtec SSM-126-L-DV | to be confirmed |

## Current, mating cycles, outgassing and open questions

| Part key | Current (A) | Mating cycles | Outgassing | Source | Open question |
|---|---|---|---|---|---|
| `bench_terminal_16` | not found | not found | not found | - | Part choice. |
| `bench_terminal_2` | not found | not found | not found | - | Part choice. |
| `bond_stud_m4` | not found | not found | not found | - | Part choice. |
| `can_split_terminator` | not found | not found | not found | - | Resistor power rating for a bus fault to the battery rail. |
| `current_monitor_3ch` | not found | not found | not found | https://www.ti.com/product/INA3221 | Four addresses only: the six monitors are split over two monitor buses. The description shows one bus pair per slot and leaves the split to schematic capture. |
| `efuse` | 5.5 | not found | not found | https://www.ti.com/product/TPS25947 | 2 mm x 2 mm leadless package needs machine assembly. Variant letter (latch-off or auto-retry) to choose. Limit-setting and lockout resistors per rail are not yet in the netlist. |
| `esd_can` | not found | not found | not found | - | Part choice. |
| `esd_jack` | not found | not found | not found | - | Part choice. |
| `fuse_holder` | not found | not found | not found | - | Part number and rating against the bench supply. |
| `harness_6` | 2.8 | 1000 | not found | https://www.harwin.com/product-ranges/gecko | Exact order code and pin count; the range is double row, so a 6-way part is 2 x 3. Outgassing figures. |
| `harness_8` | 2.8 | 1000 | not found | https://www.harwin.com/product-ranges/gecko | Exact order code. |
| `harness_power_4` | 2.8 | 1000 | not found | https://www.harwin.com/product-ranges/gecko | Whether 2 A per contact holds with all four contacts loaded; a 2 mm family is the fallback. |
| `heavy_link` | 10.0 | not found | not found | - | Part choice. |
| `link_power_closed` | 2.0 | not found | not found | - | Part number with a stated rating above 2 A at the hot-case temperature; added resistance in the rail path. |
| `patch_header` | not found | not found | not found | https://suddendocs.samtec.com/catalog_english/tsw_th.pdf | Position count per connector. |
| `patch_header_4x26` | not found | not found | not found | https://suddendocs.samtec.com/catalog_english/tsw_th.pdf | Any 2.54 mm header serves. |
| `rc_tie` | not found | not found | not found | - | Values to agree with the grounding scheme of the mission. |
| `res_pullup` | not found | not found | not found | - | Value against the bus capacitance of the bench wiring. |
| `reverse_block` | not found | not found | not found | - | Part choice; drop at 3.3 V. |
| `shunt_jumper` | 2.0 | not found | not found | - | Shunt part number with a stated current rating of 2 A or more. |
| `shunt_resistor` | 5.0 | not found | not found | - | Part number. |
| `sj_closed` | 0.5 | not found | not found | - | Neck geometry. |
| `sj_open` | 0.5 | not found | not found | - | Pad geometry and track width for the stated current in vacuum; inspection method for about 1 850 positions. |
| `sj_open_wide` | 2.0 | not found | not found | - | Whether about 2 700 positions of this size fit on the two faces. |
| `stack_header_smt` | 5.6 | not found | not found | https://suddendocs.samtec.com/catalog_english/tsm.pdf | Same pitch question as the socket. Body height not on the page read. The alignment-pin option needs holes that must not fall on a pad of the other face. |
| `stack_socket_smt` | 5.6 | not found | not found | https://suddendocs.samtec.com/catalog_english/ssm_sm.pdf | Pitch: H1 and H2 are two double-row strips on 5.08 mm centres, so the inner solder tails of the two strips face each other 2.54 mm apart. The tail span of the -DV style is not on the catalogue page; if the tails collide the surface-mount construction is not possible and the two-board sandwich applies. Insertion depth is 4.34 to 7.24 mm: a board with 10.59 mm of tail must stand at least 3.35 mm above the socket. Body height is not on the page read. No through-hole anchorage: rods and spacers carry the load. |
| `stack_socket_tht` | 5.7 | 100 | not found | https://suddendocs.samtec.com/catalog_english/esq_th.pdf | Catalogue insertion depth is 3.68 to 6.35 mm; boards with long tails enter deeper. The slot socket must sit on a spacer or take a taller body style if the tails bottom out. Wave soldering with leaded solder only, according to the catalogue sheet. |
| `standoff_m3` | not found | not found | not found | - | Height to suit the slot socket and the tail length of the boards. |
| `test_point` | not found | not found | not found | - | Part choice. |
| `toggle_switch` | not found | not found | not found | - | Contact rating against the battery current of the power system under test. |
| `tvs_rail` | not found | not found | not found | - | Stand-off voltage per rail and per battery class. |
