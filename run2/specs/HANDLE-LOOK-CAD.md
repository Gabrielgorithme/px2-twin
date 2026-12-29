# HANDLE-LOOK-CAD: the handle's soft edges go into the CAD

## Why
Gabriel asked for it on 12-28 (see HANDLE-LOOK). "Don't wait for me for CAD" (12-27): it goes in without his look first, old against new is shown after.

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-LOOK.md` (sizes per feature, STEPs), the second look at it in `C:/PX2work/scratch/handle_look/CHECK.md` if it exists, `docs/cad/HANDLE-EASY-CAD/` (scripts that drew the parts), `run2/lock/6_solidworks.md`
- `docs/handoffs/HANDLE-KEY-SEAT.md`: if it changes the key or its slots, those sizes go in here too

## Files
- Change in his CAD: only the handle parts HANDLE-LOOK names, and the assemblies that hold them; `docs/cad/HANDLE-LOOK-CAD/`, change records with their lines in `classification.json`
- Must not change: every other file (hashes before and after), `NutV2`

## Steps
1. Whole edit on a copy, then on his files, saved one by one. Sizes corrected in the existing sketches and features, named, fully defined; a chamfer or round is a feature of its own.
2. Against HANDLE-LOOK's STEPs: 0.02 mm. A. Handles and PX2: 0 errors, nothing moved, no new clash, handle down and folded.
3. Tell COORDINATOR "SolidWorks free", then the picture old against new from the saved CAD, records, handoff.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A size can't be made in the existing tree without redrawing a part.
