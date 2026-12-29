# HANDLE-LOOK-CAD: the handle's soft edges go into the CAD

## Why
Gabriel asked for it on 12-28 (see HANDLE-LOOK). "Don't wait for me for CAD" (12-27): it goes in without his look first, old against new is shown after.

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-LOOK.md` (sizes per feature, STEPs), the second look at it in `C:/PX2work/scratch/handle_look/CHECK.md` if it exists, `docs/cad/HANDLE-EASY-CAD/` (scripts that drew the parts), `run2/lock/6_solidworks.md`
- HANDLE-KEY-SEAT (does the key lock tight on both sides?) is still solving, about an hour more. Don't wait for it: do the bow piece, screws and cam mates first, the halves and key last. The coordinator writes to you if key or slots change; without word by the time everything else is saved, finish.
- `CHECK.md` above is being written now (12-29 02:50): it is there by the time your copy is done; read it before his files change

## Files
- Change in his CAD: only the handle parts HANDLE-LOOK names, and the assemblies that hold them; `docs/cad/HANDLE-LOOK-CAD/`, change records with their lines in `classification.json`
- Must not change: every other file (hashes before and after), `NutV2`

## Steps
1. Whole edit on a copy, then on his files, saved one by one. Sizes corrected in the existing sketches and features, named, fully defined; a chamfer or round is a feature of its own.
2. Against HANDLE-LOOK's STEPs: 0.02 mm. A. Handles and PX2: 0 errors, nothing moved, no new clash, handle down and folded.
3. Tell COORDINATOR "SolidWorks free", then the picture old against new from the saved CAD, records, handoff.

## From HANDLE-LOOK's audit (passed, 12-29 02:36)
- **The outer two M6x20 reach 10.85 mm into 11 mm of thread;** a bought screw's length varies by about 0.4, so one could bottom out before its head clamps: the block feels tight and is loose. Follow `CHECK.md`'s cure (thread deeper where there is metal, another stock length, or less sink of the heads). Without one: thread 12 deep if drill and tap allow it, else the hand check and the 0.5 tip trim on the drawing and the bench sheet.
- **Halves with the arm bevels are not solved** (u 0.69 is a hand estimate from 0.67): solve the knock, handle down, once on the saved halves (`docs/cad/HANDLE-EASY-CAD/saved_fe.py`, `tongue_down`) and read the bevel's end at the key slot. If it adds a peak over 0.85, the bevel ends before the slot.

## PX2's cam angle mates (from POSTS-SCREWS-CAD's audit, 12-29)
In configuration Load the mates `Angle1` and `AngleRightCam` have two solutions 85.5 degrees apart. An ordinary second save of PX2 flipped the left cam without an error, twice in two days (HANDLE-EASY-CAD, POSTS-SCREWS-CAD). On the copy first: give each cam one mate set with a single solution at the same angle (for example a plane of the cam coincident with a reference plane of the bow at that angle, or a fixed sense plus a second reference), old mates out, angles named and editable. Proof: cam places unchanged within 0.001 mm and 0.001 degrees in both configurations, three saves, reopening and ten changes of configuration without a flip, and his moving the lever or carriage by hand still works as before. If no single-solution mate does that, leave his mates and add the check of both cams' places after every PX2 save to `sw2025`'s save helper and to `run2/lock/6_solidworks.md`'s proposal in your handoff. In every case: read both cams' places after each save of PX2 here.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: full

## Out of scope; stop and park if
A size can't be made in the existing tree without redrawing a part.
