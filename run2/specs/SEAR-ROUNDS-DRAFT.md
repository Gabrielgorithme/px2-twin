# SEAR-ROUNDS-DRAFT: the sear's two larger rounds, shaped and solved on copies on Winder

## Why
Gabriel 12-22: "edit on copies and then just re do the same things really fast on msi once validated". 12-23: "parallelize with winder". SEAR-ROUNDS-CAD's slow half (room, solves, edit script) runs here while this PC's SolidWorks does something else.

## Inputs to use, not re-derive
- `run2/specs/SEAR-ROUNDS-CAD.md` (shape, limits, the steps this task takes over), `docs/handoffs/SEAR-STOP-RESOLVE.md`, its model and `room.json`.
- `run2/coord/README.md` "Rehearse on Winder", `tools/cad_rehearse.py`.

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #8, #19, #23, #24, #33; `run2/lock/3_trigger.md`; `run2/lock/6_solidworks.md`.

## Files
- Read: above
- Change: `docs/cad/SEAR-ROUNDS-CAD/`, `docs/handoffs/SEAR-ROUNDS-DRAFT.md`
- Must not change: his CAD on either PC, simulators, limits; everything SEAR-ROUNDS-CAD protects on the sear

## Numeric rules
- u <= 0.85 (#23) at both spots; 0.2 mm between moving outlines (#19).

## Steps
1. Room for both rounds over the whole coupled swing (rest, latch, break, over-travel, reset). Output: smallest mm per neighbour. No room for the lugs: corner only.
2. The final shape on a copy, solved at two densities, old beside new. Output: MPa, u.
3. `edit.py` for the sear alone, checked and rehearsed. Output: `edit.py`, `edit.rehearsal.json`, source SHA-256.

## Done when
SEAR-ROUNDS-CAD only has to replay the script, read back and take the picture.

## Size and budget
- Size: 1.25 agent-hours.
- Test budget: 5 min.
- Memory class: medium (solves on Winder; any script here over 3 GB goes through `tools.fe.pyjob`)
- needs_sw: draft
- Audit tier hint: full

## Depends on
- SEAR-STOP-RESOLVE: the model.
- CAD-RESYNC-NEXT: the current sear pose and trigger outlines.

## Out of scope; stop and park if
A round that touches another part's clearance or the trigger's behaviour: leave it out and say so.
