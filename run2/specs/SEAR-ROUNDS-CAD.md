# SEAR-ROUNDS-CAD: two slightly larger rounds on the sear, in his CAD

## Why
SEAR-STOP-RESOLVE: when the sear hits its stop (408 N, stiffest block) the nose-arm corner is at u 0.90 and the roller-axle bore at 0.86, over the 0.85 target and under the fail line. Its trial shape gives 0.74 and 0.82 at one density. Gabriel's standing rule: geometry that buys strength and is not harder to machine is done without asking, shown after.

## Inputs to use, not re-derive
- `docs/handoffs/SEAR-STOP-RESOLVE.md`, its model and `room.json` (axle-lug room reads 0.0 mm with the other parts held at the latch: not a clearance over the swing).
- PULL-CHECK-ALIGN (audit, 12-22): `CAD_BENCH_REST_DEG = -0.80` in `px2_twin/sims/latch_contact/sim.py` is a fixed label. If the drawn trigger rest or the rest bush moved, set it from the CAD read-back (better: read it from the latch spec) and judge the pull minimum again at 331 N, mu 0.05, r 38 mm: about 0.3 N per 0.1 deg.

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #8, #19, #23, #24, #33; `run2/lock/3_trigger.md`; `run2/lock/6_solidworks.md`.

## Files
- Read: above
- Change: `Components/Sear.SLDPRT` (exactly what SEAR-ROUNDS-DRAFT's rehearsed `edit.py` does, coordinator 12-23: corner R0.75 -> R1.5 on both cheeks, axle lugs R2.0 -> R2.2 with their trigger-dowel-side flank moved by up to 0.2 mm in the cheeks and the centre layer, one tangency per sketch replaced by the 2.0 mm `SpringFlank` dimension; nothing else), `docs/cad/SEAR-ROUNDS-CAD/`, `docs/cards/SEAR-ROUNDS-CAD_done.png`, `docs/handoffs/SEAR-ROUNDS-CAD.md`
- Must not change: the sear's nose and working face, its holes and pins, the nut, both triggers, the release block; self-hold, pull and creep; `cad_sync` accepts

## Numeric rules
- u <= 0.85 (#23) at both spots. 0.2 mm between moving outlines (#19), both triggers and TriggerBlockDowel included.

## Steps
0. `SEAR-ROUNDS-DRAFT` did the room, shapes, solves and rehearsal on copies: take them from its handoff, do not redo them. Replay its script(s) with `cad_rehearse.py replay SEAR-ROUNDS-DRAFT ...`, then only the steps left.
1. Room for both rounds with every part moving together over the whole coupled swing (rest, latch, break, over-travel, reset). Output: smallest mm per neighbour and where. No room for the lugs: keep R2.0 there and do only the corner.
2. The final shape on a copy, solved at two densities at both spots, old beside new. Output: MPa, u.
3. His CAD: backup, hashes, 0 rebuild errors, read-back, clearance with the nearby trigger parts only.
4. One picture, old against new, quick style.

## Done when
His sear carries the rounds that fit, with old and new u at both spots and the smallest clearance over the swing.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 10 min.
- Memory class: heavy
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- SEAR-ROUNDS-DRAFT: shape, solves and rehearsed script.
- SEAR-STOP-RESOLVE: the model.
- CAD-RESYNC-NEXT: the current sear pose and trigger outlines.

## Out of scope; stop and park if
A round that touches another part's clearance or the trigger's behaviour: leave it out and say so.
