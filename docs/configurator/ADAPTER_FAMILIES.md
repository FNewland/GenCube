# Adapter families: the fewest interface boards

This note answers one question: over the stack boards whose pin tables are loaded, how many distinct adapter builds are needed on profile GC-A, and how many boards can share a build file?

It was written from the private store of 15 December 2026 (74 imported commercial records, plus the open-hardware records of the repository). It gives counts only. Board names and pin data stay in the private store; run the command below with your own store to see which boards fall in which build.

```
python -m gencube.configurator families                 # with board names, for your own use
python -m gencube.configurator families --counts-only   # the text below
```

## Result

Adapter families on profile GC-A: which boards can share one adapter build

94 parts considered: 27 stack boards need an adapter, 1 need none, 35 have no pin table loaded, 14 have no stack connector, 17 are reference or mechanical records.
Distinct builds for the 27 boards: 27 when blocked pins must match too; 26 when only the connections and links must match (an adapter blank is open by default, so its blocked pins are open on every build); 9 when one build may also close a connection that lands on a pin a board does not use.

| Blank | Boards | Builds, strict | Builds, by connections | Builds, merged |
|---|---|---|---|---|
| computer blank | 8 | 8 | 8 | 4 |
| load-board blank | 12 | 12 | 12 | 3 |
| power-system blank | 7 | 7 | 6 | 2 |

Same blank, same blocked pins, same links: 27 builds; 0 of them serve more than one board (0 boards).

| Boards per build | Builds |
|---|---|
| 1 | 27 |

Same blank, same connections and links: 26 builds; 1 of them serve more than one board (2 boards).

| Boards per build | Builds |
|---|---|
| 2 | 1 |
| 1 | 25 |

Merged, where a build may close connections on pins a member board does not use: 9 builds; 6 of them serve more than one board (24 boards). This count holds only if every pin table is complete, because a pin that a table leaves out is taken as unconnected.

| Boards per build | Builds |
|---|---|
| 10 | 1 |
| 4 | 1 |
| 3 | 2 |
| 2 | 2 |
| 1 | 3 |

## How to read it

- **Strict** is the definition of the build brief: the same blank, the same blocked pins and the same links. Under it almost no two boards share a build, because nearly every board uses its own set of pins outside the core.
- **By connections** drops the blocked pins from the comparison. An adapter blank is open by default, so a pin that one board uses and another does not is open on both builds. This is the count of physically different builds if each build closes exactly the connections its board uses.
- **Merged** lets one build close a connection that a member board does not need, provided that board has nothing on the pin. This is the fewest builds, and it is the count to plan the first hardware against. It holds only if every pin table is complete: the pin tables of the commercial boards were read by text extraction and are recorded as `extracted`, and a pin that a table leaves out is taken as unconnected. Check each table against its vendor document before a merged build is released.

The boards counted as "no pin table loaded" include units whose record does not say whether they have a stack connector. Options were taken at their defaults; a board ordered with another option set may fall in another build.

## What it means for the adapter blanks

- Three blanks are enough for every board analysed: each board falls under the load-board, power-system or computer blank by its category.
- 27 boards need an adapter and 1 keeps to the core pins as delivered.
- 9 merged builds serve the 27 boards, against 27 under the strict definition. A build file per board stays acceptable (owner ruling); the merged count shows how far the number of distinct builds to verify can come down once the pin tables are confirmed.
- The count will move as vendor pin tables are added to the store, so run the command again after each import.
