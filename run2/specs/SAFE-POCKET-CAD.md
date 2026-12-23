# SAFE-POCKET-CAD: one round, slightly larger safety pocket in TriggerLeft, in his CAD

## Why
SAFE-REAL (12-23): with Safe on, the trigger stops 1.54 deg before the release (nominal), 0.68 deg on SAFE-NEW's tolerance stack, and Safe can refuse to go in (pocket too narrow in 16 % of random builds). One round pocket gives 2.12 and 1.26 deg, and 0.3 % refusals. His standing rule: geometry that buys margin and is not harder to machine is done without asking, shown after.

## Inputs to use, not re-derive
- `docs/handoffs/SAFE-REAL.md`, table "The pocket in the CAD" (radius, centre, check value 1.29 deg), its audit notes; `docs/safe_new/safe_real.py`.
- `run2/coord/README.md` "Rehearse on Winder": one part, so `tools/cad_rehearse.py` rehearse then replay fits; without it, a copy here first.

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; `run2/lock/3_trigger.md` safety lines; `run2/lock/6_solidworks.md`.

## Files
- Change: `TriggerLeft.SLDPRT` (`SafetyKeyholeSketch` only), `docs/cad/SAFE-POCKET-CAD/`, `docs/cards/SAFE-POCKET-CAD_done.png`, `docs/handoffs/SAFE-POCKET-CAD.md`
- Must not change: slot 3.00, waist R0.3, the cheek, stops and pivot, TriggerRight, the nut; `cad_sync` accepts

## Numeric rules
- Walls 1.5 mm guideline (1.62 left to the front arm's edge). Lengths to 0.05 mm.

## Steps
1. His file's SHA-256 against SAFE-REAL's (938ab52d...); different: compare before going on. Output: hash.
2. The sketch: the R2.08 two-ended pocket becomes one R2.15 circle at the table's centre, on a copy. Output: read-back of radius, centre, waist, slot, smallest wall; 0 rebuild errors.
3. SAFE-REAL's script on the exported shape. Output: Safe stop, margin nominal and on the stack, share of refusals.
4. His CAD: backup, the edit, save, read-back.
5. One picture, old against new, quick style.

## Done when
His TriggerLeft has the round pocket, and the margins recomputed from its export match SAFE-REAL's within 0.05 deg.

## Size and budget
- Size: 0.75 agent-hours.
- Test budget: 5 min.
- Memory class: light
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- SAFE-REAL: the pocket's place and script.
- SLIDER-STOP-MATE: a rebuild of PX2 must not move parts before the next CAD edit.

## Out of scope; stop and park if
The sketch cannot be changed without touching another feature.
