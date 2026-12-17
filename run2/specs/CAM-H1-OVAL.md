# CAM-H1-OVAL: an oval / slot-shaped H1 cable-hook boss on the cam (Gabriel 12-17, study)

Tier 1 study with a SolidWorks trial on a COPY. Gabriel 12-17: "Both 190g bolt and study of oval (or slot shaped)
boss" (DESIGN_LOCK, "Lightest bolt 190 gr"). This is the H1 cable-hook boss (R8, Ø6.97 hole, the cable's end loop
hooks over it), not the main string post.

## Background
- The H1 root (the R0.5 fillet at the foot of the boss, trial-13 cam, FE-1212) is at fatigue factor 0.90 at 154 gr
  (E37-SWITCH F1, 25 000 cycles, 358.9 MPa allowed); 1.0 is reached at about 185-190 gr (docs/bolt/bolt_190/).
- DRY-LOADS (12-12) estimated by hand a factor of about 1.23 on the root for an oval post with a 6.2 mm slot
  ("oval / stadium post stretched away from the pull", H1 toward 82 deg; `docs/dryfire/stadium_post.py`).
- DRY-FIX (12-13) dropped an oval MAIN string post as "not easy": the groove is turned round the post, the cam
  outline would grow 3.2 mm and the eye would get longer. Check whether H1 has the same problem or not.

## What to do
1. Copy the cam part (LeftCam, and its mirror if needed) to a scratch folder and work only on the copy. Never save,
   rename or rebuild Gabriel's files (`run2/DESIGN_LOCK.md` SolidWorks rules).
2. Draw the oval / slot H1 boss on the copy, with Gabriel's cutters and corner radii (DESIGN_LOCK shop rules): say each
   new face's tool, setup and direction.
3. Check the cable loop seat, the string and cable paths, and clearance through the full cam rotation (the 0.2 mm rule
   and the existing interference checks).
4. Converged FE of the root (tools/fe, CalculiX, two mesh densities) at the 154 gr shot and at dry fire, then the
   factor at 154 and 190 gr scaled the same way as E37-SWITCH F1. Today's round boss is re-run with the same mesh as
   the reference.

## Rules
Study only. No CAD saved, no limit lowered, no check redefined. Numbers labelled simulated / hand / estimate. Tier 1:
leave `established` / `superseded` empty in the result block.

## Handoff
docs/handoffs/CAM-H1-OVAL.md: plain recommendation first (worth doing or not, and why), the H1 factor at 154 / 190 gr
for round and oval, an outline picture old against oval, what changes for the cable loop and for the cutters, and
## Decisions. Files under docs/cam_h1_oval/.
