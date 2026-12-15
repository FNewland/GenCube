# Mechanical adapters and load paths (stream E2)

**Status: open-hardware designs and analyses, unbuilt, unverified, not for flight.** Français : [README.fr.md](README.fr.md)

| Document | Content |
|---|---|
| [STRUCTURAL_MODEL.md](STRUCTURAL_MODEL.md) | The stack structural model: assumptions with their confidence, results, the check made on each result, measurements to make on first hardware |
| [ENVELOPE_TABLE.md](ENVELOPE_TABLE.md) | Pre-analysed stack envelope by band (generated) |
| [PITCH_DECISION.md](PITCH_DECISION.md) | Board pitch: what each candidate implies, and a proposal for the owner |
| [PITCH_TABLE.md](PITCH_TABLE.md) | Pitch table (generated) |
| [PARTS_AND_MASS.md](PARTS_AND_MASS.md) | Reference parts, sizes, masses in 6061 and 7075 (generated) |
| `hardware/mechanical/LOAD_PATH.md` | Load, bonding and thermal paths |
| `hardware/mechanical/UPLOAD_LIST.md` | Vendor dimensions to upload or measure |

## Commands

```
python -m gencube.mech check-stack examples/mech/mission_1u_stack.yaml   # stack of a MissionProject against the envelope
python -m gencube.mech check-stack --masses 100,120,80,90 --size 1U      # station masses in grams, from the lower end
python -m gencube.mech envelope [--write]     # show or recompute the envelope table
python -m gencube.mech board                  # board first mode against mass
python -m gencube.mech bolt                   # preload budget, bolt and thread checks
python -m gencube.mech pitch                  # pitch table
python -m gencube.mech thermal                # tie as a T1 bracket
python -m gencube.mech parts                  # parts and masses
python -m gencube.mech build                  # drawings, records, upload list, tables, STEP files
```

Add `--lang fr` before the command for French output. `check-stack` returns 0 when the stack is inside the envelope and complete, 1 otherwise. For a mission file it takes the slot plan of the configurator (public catalogue): board pitch from the profile, 13.6 mm more under each board that needs an adapter (`gencube hw height`), so its stack length is the one the design report states.

## Where things are

Code in `src/gencube/mech/`, tables in `data/mech/` (each with a `schema:` key, source and confidence), tests in `tests/mech/`, design files in `hardware/mechanical/`.

The stack check reads the stack parts of a mission file in position order and takes each mass from the part record. A part with no recorded mass is given 150 g for the run and the result is marked incomplete. `--masses` beside a mission file gives working masses for one stack, in position order (`?` keeps the record value); the output names them and says that the result holds for those masses only. The check takes existing ties from `--tie`; it does not read a tie part listed in the mission file.
