# Board pitch: decision support

**Status: decided by the owner on 15 December 2026 at 15.0 mm (recorded in `data/profiles/gc-a.yaml`); this note is kept as the reasoning. Analysis only; unbuilt, unverified, not for flight.** Français : [PITCH_DECISION.fr.md](PITCH_DECISION.fr.md)

Before the ruling the profile `GC-A` listed three candidates: 15, 15.24 and 16 mm. The numbers for each are in [PITCH_TABLE.md](PITCH_TABLE.md), computed by `python -m gencube.mech pitch` from `data/mech/pitch_options.yaml`. Connector values come from research note 10 (sections A1.3, A2 and B1.4).

## The insertion-depth question

The usual stack connector, Samtec ESQ-126-39-G-D, has an 11.05 mm body and a 12.19 mm tail. Through a 1.6 mm board, 10.59 mm of pin shows below. The length of pin inside the socket of the board below is therefore 23.24 mm less the pitch: 8.24 mm at 15 mm, 8.00 mm at 15.24 mm and 7.24 mm at 16 mm. The catalogue line for the ESQ gives an insertion depth of 3.68 to 6.35 mm. Every candidate exceeds it, by 1.89, 1.65 and 0.89 mm. A pitch between 16.89 and 19.56 mm would sit inside the line, and no convention in use does.

Pumpkin and ISISPACE boards are sold for 15 mm, so the socket body evidently accepts a longer post than the catalogue line states. That is an inference from practice. It has to be settled with Samtec or by measuring the free depth of the socket, before the first stack is assembled.

One reading may resolve it. Research note 10 records the PC/104 figure as "0.600 in spacers". If 15.24 mm is the spacer length, the pitch with a 1.6 mm board is 16.84 mm and the engagement is 6.40 mm, at the catalogue maximum. The catalogue line and the PC/104 standard would then agree, and the 15 mm CubeSat habit would be the outlier. This is derived here from the wording of the note and needs checking against the PC/104 specification.

## What each pitch implies

| | 15.0 mm | 15.24 mm | 16.0 mm |
|---|---|---|---|
| Used by | Pumpkin, ISISPACE | PC/104, VST104 | LibreCube |
| Spacer between boards | 13.4 mm | 13.64 mm | 14.4 mm |
| Pin engagement | 8.24 mm | 8.00 mm | 7.24 mm |
| Tallest part above a board, with 4 mm below and 0.4 mm clearance | 9.0 mm | 9.24 mm | 10.0 mm |
| Pumpkin heights (7 mm above, 4 mm below) | fit | fit | fit |
| LibreCube heights (8.5 mm above, 4.5 mm below) | fit with 0.4 mm to spare | fit | fit |
| Boards per 1U in 92 mm of stack length | 6 | 6 | 5 |
| Boards per 1U with one adapter blank | 5 | 5 | 4 |
| Free band for the mid-stack tie plate | 2.4 mm | 2.64 mm | 3.4 mm |

The count of six boards assumes 92 mm between the end adapters and that the rod ends and nuts sit in the thickness of the structure's end frames. Without that, count five.

## The pitch with an adapter blank inserted

An adapter blank sits between two boards. The distance between those two boards is read from the electrical hardware design (`gencube hw height`): 28.6 mm, which is one 15 mm pitch plus 13.6 mm (research note 10 gives 28 to 29 mm). The two spacers of that gap are cut to place the blank. The blank sits with its header seated on the socket below, with a lower engagement of 5.84 mm; the upper engagement is 7.24 mm, the catalogue maximum of the blank's socket. Two connector body heights in that budget are estimates.

These figures rest on two connector body heights (2.5 mm for the TSM header, 8.5 mm for the SSM socket) that were not in the catalogue pages read. They are marked unknown in the data file. Measure both parts before cutting spacers.

## Proposal

**15.0 mm for the GC-A cage**, to be confirmed by the owner.

- Most commercial stack boards are designed for it, and its height rules (7 mm above, 4 mm below) are the ones vendors print.
- It gives six boards per U, or five with an adapter blank.
- An adapter blank adds 13.6 mm to the stack (hardware design value), with the blank seated; the upper engagement is then at the catalogue maximum.
- LibreCube boards still fit, with the smallest clearance.

What it costs: the largest overshoot of the catalogue insertion depth (1.89 mm), the thinnest tie plate (2.0 mm in a 2.4 mm band), and no room for a board that uses the full 11 mm top height allowed by ISO 17981, which then has to go at the top of the stack.

The case for 16 mm is the engagement (0.89 mm over) and the extra millimetre of height, at the price of one board per U. If the Samtec answer is that posts must not exceed 6.35 mm, none of the three candidates is acceptable with the -39 connector and the decision reopens with 16.84 mm or a shorter-tailed connector.

The stack envelope is computed at 15 mm. `python -m gencube.mech envelope --write --pitch 16` recomputes it. `data/profiles/gc-a.yaml` is not changed by this stream.
