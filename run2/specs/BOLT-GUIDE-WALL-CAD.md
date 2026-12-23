# BOLT-GUIDE-WALL-CAD: the bolt guide's wall 0.2 mm higher, in his CAD

## Why
BOLT-GUIDE-REAL (12-23): the bolt is held in every case run, but the wall beside a lifted bolt is only 0.08 mm over the 1.35 mm guideline after 0.05 of machining (0.04 with the string low at the latch). 0.2 mm more wall gives 0.24 / 0.21. His standing rule: geometry that buys margin and is not harder to machine is done without asking, shown after.

## Inputs to use, not re-derive
- `docs/handoffs/BOLT-GUIDE-REAL.md`: "Next steps" (dimension, what to read back), its clearance table; `docs/bolt/guide_real/results.json`; `px2_twin/sims/bolt/guide_real.py`.
- `docs/handoffs/BOLTGUIDE-WALLS.md`: how the string passes the cradle, 20 deg slopes.
- `run2/coord/README.md` "Rehearse on Winder": one part, so rehearse then replay fits; without it, a copy here first.

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; `run2/lock/6_solidworks.md`; what `git grep -n -i "guide" run2/lock` says about his guide.

## Files
- Change: `BoltGuide.SLDPRT` (`D4@Sketch1` 1.78 -> 1.98 mm only), `docs/cad/BOLT-GUIDE-WALL-CAD/`, `docs/cards/BOLT-GUIDE-WALL-CAD_done.png`, `docs/handoffs/BOLT-GUIDE-WALL-CAD.md`
- Must not change: trough radius, floor line, slopes' 20 deg, R5 rounds, any other part; `cad_sync` accepts (coordinator)

## Numeric rules
- 1.35 mm of wall beside the lifted bolt is a guideline, never a breach. Lengths to 0.05 mm.

## Steps
1. Before any edit, on paper and existing models: the dry-fire string passing the higher crest in both directions. Output: climb, extra string force against today's, does it catch on a slope or edge (yes / no and why), smallest clearance above the crest. If it catches or loses clearance today's wall has: stop, no edit, report.
2. His file's hash against BOLT-GUIDE-REAL's (4c4dbd6b...). The edit on a copy. Output: read-back list of the handoff's Next steps, 0 rebuild errors.
3. `guide_real` on the exported shape. Output: margins, one line per bolt.
4. His CAD: backup, the edit, save, read-back. No export into `OneDrive\PX2\STEP`.
5. One picture, old against new, quick style.

## Done when
His BoltGuide has the 1.98 wall and the margin after machining recomputed from its export is 0.20 mm or more; or step 1 stopped it with the reason.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 5 min.
- Memory class: light (under 2 GB per script)
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- BOLT-GUIDE-REAL: the shape and the model.
- SLIDER-STOP-MATE: a rebuild of PX2 must not move parts before the next CAD edit.

## Out of scope; stop and park if
The file differs from the hash in a way that touches the cradle, or it is open with unsaved changes.
