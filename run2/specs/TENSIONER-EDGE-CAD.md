# TENSIONER-EDGE-CAD: the tensioner's low rear edge without a yield mark in a dry fire

## Why
PARTS-RING (12-30), checked by an independent auditor: in a dry fire the tensioner's arm swings at about 490 Hz and the low edge of its rear corner reads u 1.05 to 1.12 at 5 % damping, 1.26 to 1.35 at the likely 2 %, against 0.60 at rest load. Elastic-plastic: a mark under 0.6 mm deep, no bend, but still yield on a part where Gabriel accepted none. A second spot on the same edge, at a 0.2 mm ledge in the CAD, reads 1.14 to 1.21. All simulated on assumed inputs. Shape cure without asking (12-21 rule): cheap, hidden, no extra set-up.

## Inputs to use, not re-derive
- `C:/PX2work/scratch/audit_parts_ring/AUDIT.md` (its cure solved in the geometry kernel: rear corner 1.5 mm back, one unbroken 1.0 to 1.5 mm chamfer along the low edge, no ledge: 0.85 at 5 %, 0.96 at 2 %; a leftover step undoes it), `C:/PX2work/scratch/dryfire_ring/` (method, cures tried)
- `docs/handoffs/TENSIONER-CHAMFER-CAD.md`, `MOUNT-TAKEUP`'s and `DRYFIRE-SLIM`'s handoffs (contact solve, his chamfers, 15 mm stock), `run2/lock/6_solidworks.md`

## Steps
1. On copies: how far back the corner can go with at least 0.5 mm to the handle's nose; the low edge as one smooth run (chamfer or round) without a ledge. Try what else is free: the low edge's size, the arm's underside a little deeper where there is room to the body plates. Aim: u at most 0.85 at 5 % and clearly under 1.0 at 2 %, at both spots and at the judged top corner. Say what the aim costs if it isn't reached.
2. **His visible chamfers stay as they are** (he asked for them back on 12-28), the outline seen from above and the side stays his; corrected at the source, named dimensions, both hands.
3. Machining: which set-up cuts the new edge; none added, cutters he has.
4. Real joint contact solve at two mesh densities for the shape chosen, ringing with the auditor's hold (screwed to the riser's lip), gap to the body plates on the swing.
5. Clearances in Load and Preload, both handle positions, the cable's path and knob adjustment range.
6. Real files only on the coordinator's go: backup, one by one, read back, old against new picture.

## Done when
The low edge is under yield with the numbers above on the saved shape, nothing visible changed but the hidden edge, 0 errors.

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
Only a visible change or an extra set-up would do it: bring the picture and the numbers.
