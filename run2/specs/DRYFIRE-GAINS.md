# DRYFIRE-GAINS: small shape gains on the parts close to the limit in a dry fire, in his CAD

## Why
Gabriel 2026-12-22, on DRYFIRE-REJUDGE's question: "Yes, my real cord: parts keep their size, the few close to the limit get small gains, and after any dry fire you check the cams and replace the knob screws". At the real cord's stiffest (EA 313 kN, cable 3481 N) four parts are over the 0.85 target.

## Inputs to use, not re-derive
- `docs/handoffs/DRYFIRE-REJUDGE.md`, `docs/dryfire/rejudge/table.md`: cable knob's thin lip u 1.01, limb clamp axle bore end 0.94, Tensioner slot edge 0.90 and rear corner 0.87, rear limb holder slot corner 0.86.
- The model each row names (AS-SIZE-FE for the lip, the clamp's contact model, TENSIONER-SLOT-NOSE's and TENSIONER-CORNER's, the holder's).
- `docs/handoffs/BOLTGUIDE-WALLS.md`: the string rises 1.34 mm over 20 deg slopes; its force was not computed. `docs/handoffs/DRYFIRE-RING.md` (string speed about 91 m/s there).

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #19, #23, #24, #28, #33b; `run2/lock/2_build.md` "Dry fire", 12-13 lines (the knob keeps its full slot); `run2/lock/6_solidworks.md`.

## Files
- Read: above
- Change: `CableKnob`, the limb clamp, the rear limb holder and the Tensioner in his CAD (rounds and wall thickness at the named spots only), `docs/dryfire/gains/`, `SHOPPING_LIST.md` (step 7), the bench sheet's torque line (step 6), `docs/cad/DRYFIRE-GAINS/`, `docs/cards/DRYFIRE-GAINS_done.png`, `docs/handoffs/DRYFIRE-GAINS.md`
- Must not change: outer sizes that show, slots and ranges of movement, bought parts, the cams, the nut; `cad_sync` accepts; any limit

## Numeric rules
- u <= 0.85 (#23) at cable 3481 N on each part's own yield. The lip must at least end under 1.
- 0.2 mm between moving outlines (#19).

## Steps
0. `DRYFIRE-GAINS-DRAFT` did the room, shapes, solves and rehearsal on copies: take them from its handoff, do not redo them. Replay its script(s) with `cad_rehearse.py replay DRYFIRE-GAINS-DRAFT ...`, then only the steps left.
1. Room at each spot, and which of his cutters makes the new shape. Output: mm per spot.
2. Lip first, then clamp, holder, Tensioner: one shape each, two at most, solved in the row's own model with the old shape beside it. Output: MPa and u, old and new; two densities at the final shape. The lip on both cord-pressure laws of AS-SIZE-FE (rope wrap as main case, cos law as upper band: today u 1.01 and 1.17-1.20), both reported.
3. A part whose small change cannot reach 0.85: keep the best small shape, say what is left and why. No new study, no bigger part.
4. Apply on a copy, then in his CAD: backup, hashes, 0 rebuild errors, read-back, clearance against the nearby parts only (small copies: the check on the full PX2.SLDASM has crashed SolidWorks).
5. Bolt guide, by hand only: force of the string on the 20 deg slope in a dry fire, on the guide's wall and on the string, as a range. Output: one line with its label.
6. Knob screw torque window at 3481 N, with the new lip: 5.0-5.6 N.m was set at a lower dry-fire load (seating the head without friction needs 4432 N, clamp band 4.17-5.83 kN). Output: window, or the friction it relies on, labelled.
7. `SHOPPING_LIST.md`: knob screws M6x20 in 12.9 only and replaced after any dry fire; axle load 1814 N in the 190 gr shot, so state the Koyo HK0608 at u 0.93 and drop the SKF spare (1.05, over its static rating) unless its data sheet says otherwise.
8. One picture, old against new, quick style.

## Done when
Each of the four has old and new u at 3481 N and its new shape in his CAD, or the reason it stays.

## Size and budget
- Size: 2.5 agent-hours.
- Test budget: 5 min.
- Memory class: heavy
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- DRYFIRE-GAINS-DRAFT: shape, solves and rehearsed script.
- DRYFIRE-REJUDGE: the table and loads.
- CAD-RESYNC-NEXT: the edits so far are read into the twin first.

## Out of scope; stop and park if
A gain clearly harder to machine, one that changes the look, or a bigger part: leave it out and say so.

## Added from DRYFIRE-GAINS-DRAFT's audit (12-23)
- **Limb clamp, limb slot's face over the axle bore:** the new shape is still at 468 MPa, u 1.02 (tension 495) at 3481 N. "One dry fire with no yield" is a real limit and only Gabriel lowers it. First look for a cheap shape gain there (geometry first). If none fits, run one elastic-plastic solve of the final shape and report the permanent strain and its depth, then park with `needs_human` for his decision: the solve informs him, it does not pass the limit by itself. His 12-13 acceptance of a small permanent mark was about the cams.
- **Cable knob, bottom edge of the countersink:** the smaller mouth raises it from 578/654 to 731/855 MPa at the high clamp (5.83 kN), contact edge with a rigid head, not converged. Set the torque window with this edge in view (bedding-in, loss of clamp), not from the lip alone. Add "check the knob seat" to the after-a-dry-fire inspection.
- **Clearances not measured yet:** `clearance.json` has no CableKnob entry and `clearance.py` cannot place it. After the edit, measure in CAD: cable 1.00 mm, Tensioner 4.05 mm, M6x20 past the nut by 1.0 mm, and the screw head, which sits 0.4 mm higher.
- **Compute:** Winder is off limits until Gabriel has looked at it (blue screen 12-23 06:48). Solve here behind `tools/fe/memgate.py`, peak under 3 GB, or wait.
- **Cams, one small extra (from CAM-STRONGER-CAD's audit, 12-23; the only cam change allowed here):** the cable groove's end corner in `LeftCam` and `MirrorLeftCam`, floor-to-wall edge from (1.58, 10.88, -0.6) to (1.64, 11.28, -0.6), is sharp in the CAD and reads 185 then 265 MPa, still rising; with R0.1 it is 152 MPa (u 0.45). Put a small round there, R0.2 if it fits and at least R0.1, both cams, backup first, 0 rebuild errors. Solve that corner once on the new export and read the margin again at the judged spots (it must stay >= 1.3). If SolidWorks refuses the round, leave the cams as they are and write the corner radius (>= 0.1 mm, no sharp-cornered tool) in the cam's machining notes. Files added to Change: `LeftCam`, `MirrorLeftCam`.
