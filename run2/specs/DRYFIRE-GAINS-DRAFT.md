# DRYFIRE-GAINS-DRAFT: the four small dry-fire shape gains, shaped and solved on copies on Winder

## Why
Gabriel 12-22: "edit on copies and then just re do the same things really fast on msi once validated". 12-23: "parallelize with winder". The slow half of DRYFIRE-GAINS (room, shapes, solves, edit scripts) runs here.

## Inputs to use, not re-derive
- `run2/specs/DRYFIRE-GAINS.md`: its inputs, numeric rules and "Must not change" hold here; this task does its steps 1 to 3 and the copy half of step 4.
- `run2/coord/README.md` "Rehearse on Winder", `tools/cad_rehearse.py`.

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #19, #23, #24, #28, #33b; `run2/lock/2_build.md` "Dry fire", 12-13 lines; `run2/lock/6_solidworks.md`.

## Files
- Read: above
- Change: `docs/dryfire/gains/`, `docs/cad/DRYFIRE-GAINS/`, `docs/handoffs/DRYFIRE-GAINS-DRAFT.md`
- Must not change: his CAD on either PC, limits, the load case (313 kN, cable 3481 N)

## Numeric rules
- u <= 0.85 (#23) at cable 3481 N on each part's own yield; the lip at least under 1. 0.2 mm between moving outlines (#19).

## Steps
1. Room at each spot, and which of his cutters makes the shape. Output: mm per spot.
2. Lip, clamp, holder, Tensioner: one shape each, two at most, old beside new in the row's own model. Output: MPa, u; two densities at the final shape; the lip on both cord-pressure laws.
3. One edit script per part, each rehearsed alone, so one bad part never blocks the others. Output: scripts, rehearsal files, source SHA-256.

## Done when
DRYFIRE-GAINS only has to replay the scripts, read back, check clearance and do its hand steps 5 to 8.

## Size and budget
- Size: 2 agent-hours.
- Test budget: 5 min.
- Memory class: medium (solves on Winder; any script here over 3 GB goes through `tools.fe.pyjob`)
- needs_sw: draft
- Audit tier hint: full

## Depends on
- DRYFIRE-REJUDGE: the table and loads.

## Out of scope; stop and park if
A gain clearly harder to machine, one that changes the look, or a bigger part: leave it out and say so.
