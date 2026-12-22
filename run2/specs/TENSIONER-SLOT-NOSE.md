# TENSIONER-SLOT-NOSE: more metal round the end of the Tensioner's knob slot, in his CAD

## Why
TENSIONER-SLOT-CONTACT: in a dry fire the outer forward edge of the slot, B(-187.7, 36.4, 17), passes yield: u 1.07 at 3005 N and 1.17 at 3245 N (knob clamp 4.17 kN, the low end of its spec). It governs the Tensioner now. The shot is fine (u 0.52). Gabriel's standing rule: geometry that buys strength and is not much harder to machine is done without asking, shown after.

## Inputs to use, not re-derive
- `docs/handoffs/TENSIONER-SLOT-CONTACT.md` and `docs/tens_resolve/slot_contact/` (the contact model, cases `low_shot`, `low_3005`, `low_3245`); nose R7.45, wall 4.4 mm today. `docs/handoffs/TENSIONER-CORNER.md` (edit route, his file's hash b286aa92).

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #19, #23, #24, #28, #33b; `run2/lock/6_solidworks.md` (edit rules).

## Files
- Read: above
- Change: `Tensioner.SLDPRT` (the wing's nose round the slot end and its edges only), `docs/tens_resolve/slot_nose/`, `docs/cad/TENSIONER-SLOT-NOSE/`, `docs/cards/TENSIONER-SLOT-NOSE_done.png`, `docs/handoffs/TENSIONER-SLOT-NOSE.md`
- Must not change: the slot itself and the knob's range; the rear corner (R3 + R1.5); his root fillet; any other part; `cad_sync` accepts

## Numeric rules
- u <= 0.85 (#23) on 460 MPa at 3005 N and, if there is room, at 3245 N; no yield at both is the least. Shot on 338 MPa stays under 0.85.
- 0.2 mm between moving outlines (#19), cable loop included.

## Steps
1. Room round the nose over the knob's and the handles' whole range and folded: what a wider or longer nose, or a thicker wing there, would touch. Output: mm per direction.
2. At most four shapes in the same contact model at `low_3245`, low clamp: wider nose, longer nose, rounded outer edge, both. Output: MPa per shape, and that the peak did not move to a worse place.
3. The smallest edit that passes: also `low_3005`, `low_shot`, second density at the governing spot.
4. On a copy, then his CAD: backup path, hashes, 0 rebuild errors, read-back, interference as TENSIONER-CORNER did.
5. One picture, old against new, quick style.

## Done when
His Tensioner carries the shape, both dry-fire loads old -> new, only that part changed.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 5 min.
- Memory class: heavy
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- TENSIONER-SLOT-CONTACT: the model.

## Out of scope; stop and park if
No shape stops the yield at 3005 N within the room, or the only one is clearly harder to machine or changes the look: no edit, give the best shape and its number.
