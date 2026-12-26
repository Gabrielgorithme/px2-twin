# GUIDE-LUG: a larger round at the bolt guide's front lug, and the play written down

## Why
PLATE-CAD saved the closed pockets on 12-26. Its audit found one spot over the 0.85 target: the guide at its front lug, u 0.86 to 0.87 at the 9-in-10 load and 1.08 in the worst of 30 dry fires (simulated, 0.05 mm play). Geometry comes first and needs no question (Gabriel 12-21); nothing of it is machined yet.

## Inputs to use, not re-derive
- `docs/handoffs/PLATE-CAD.md` (numbers, "keep the front lug at 0.87" and why), `docs/cad/PLATE-CAD/` (`strength.py`, `check.py`, replay, change log)
- `docs/dryfire/guide_glue/README.md` 3 to 5 (shape, loads, room)

## Lock lines
`run2/lock/2_build.md` "Bolt guide, settled"; `run2/lock/6_solidworks.md`; DESIGN_LOCK "Do it without asking"; correct the original sketch, never stack a feature.

## Files
- Change: BoltGuide, and SliderBody_SlotMaster or both MidPlateV2 only if the front pocket must grow. Backup first
- New: `docs/cad/GUIDE-LUG/`, a change record in `data/cad_snapshots/` WITH its line in `classification.json`, the handoff with the `cad_sync` accept commands for the coordinator
- Must not change: the carriage, the nut, both OutPlateV2

## Steps
1. On copies or in the FE model first: a round larger than R2.0 at the front lug's ends (longer front pocket or shorter lug). Aim: u 0.85 or less at 9 in 10 at 0.05 mm play, worst of 30 lower than 1.08, nothing else higher than today. The 1.2 mm end mill still reaches the pocket.
2. If no shape within the room gains at least 0.02: change nothing, say so, close.
3. Otherwise edit the existing sketch or dimension, save, read back; room to the carriage at least 0.2 mm (0.217 today).
4. Write the play in the plate and guide drawing notes and the assembly steps: 0.05 mm up and down, 0.1 at most, checked with a feeler gauge (the plate's rear pocket goes from u 0.62 to 0.85 between 0.05 and 0.15 mm).
5. Whole-assembly checks only after the save, each in its own call (SolidWorks crashed on one on 12-26).

## Done when
The front lug is at the target, or the handoff shows why it stays; the play is in the notes; old against new picture only if the shape changed.

## Size and budget
- Size: 1 agent-hour. Test budget: 15 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
The plates' web or pockets get weaker than today.
