# HANDLE-GRIP: the grip Gabriel picked, solved for strength, with mock-up files

## Why
Gabriel, 12-26, after comparing four grips on the 3D page: "My pick : A with wood on top". Grip A: his first prototype's swept line, a polished metal band from the bow to the toe between two knurled walnut fields, walnut cheeks on the upper part. It is a drawing with hand sums only. This task gives it the same proof HANDLE-DESIGN-6 gave the old grip, on the same hinge. He gives the CAD go himself, later: nothing here touches his CAD.

## Inputs to use, not re-derive
- `C:/PX2work/scratch/grip/A/result_pick/`: `for_fe.md` first (solids, frame, thin places, what to check first), `NOTES.md`, `handle.json`, `solids/` (STEP of bones, woods, core; the bow body halves and cheeks as STL). READ ONLY: copy what you use
- The hinge, loads and solves: branch `run2/HANDLE-DESIGN-6`, `docs/handles/fold/option6/` (`fe.py`, `loads.py`, `check.py`, `DESIGN.md`) and `docs/handoffs/HANDLE-DESIGN-6.md`; today's other solids `C:/PX2work/scratch/handle_6_solids/`
- `C:/PX2work/run2_state/HANDLE_WORRIES.md`

## Lock lines
DESIGN_LOCK rule 2 (his pick is the look); u 0.85 or less; no sharp vertical inside corner; no custom steel parts; `run2/lock/2_build.md` handle lines; `run2/lock/6_solidworks.md` "Old shapes are removed, never erased with a cut"

## Files
- First step: bring that branch's files over WITHOUT its history (one commit carries two 55 MB STEP files): `git checkout run2/HANDLE-DESIGN-6 -- docs/handles/fold/option6 docs/handoffs/HANDLE-DESIGN-6.md` and its `docs/cards/HANDLE-DESIGN-6_*.png`. Never merge or cherry-pick it. Commit no STEP, STL or BREP
- New: `docs/handles/fold/grip_a/`, handoff
- Must not change: his CAD, the twin, `C:/PX2work/scratch/grip/`

## Steps
1. Solve with option6's loads (400 N knock down and folded, the folded lock, 150 N sideways both ways, cocking 25 000 times by hand): bones, tongue, key, and the bow body halves (new outside, metal front). Once without the wood: glue must not be needed. Two meshes where u is 0.6 or more. Judge the bone's lower stiffness (0.60 of the old one at u 38) by how far the grip end moves, old against new.
2. Over the target anywhere: thicken or round inside, where he can't see it. Outline, band, cheek split and fold stay as picked. A visible change is a question: park.
3. Whole fold again on the final solids: overlaps, clearance to the arm, hand room (at least 25 poses).
4. Mock-up to hold: STL files for a 3D printer in `C:/PX2work/scratch/grip/mockup/`, the grip down with the upper part and a bit of the bow piece, as few pieces as possible, each flat on a 256 x 256 x 256 mm bed, holes for his M5 screws, knurl included; a second set with the cheeks fully in wood is not needed. One line each: what to feel for (from the worries list). Don't start or open a slicer.
5. `DESIGN.md` part 6 (the CAD list) rewritten for this grip: which of today's features go, are edited or kept; stock (20 mm 7075 plate), set-ups, cutters (2 mm ball for the knurl); mass old against new.
6. If a solid changed: say which, and put the new meshes in `C:/PX2work/scratch/grip/mockup/final/` in `handle.json`'s format so the coordinator can update the page.

## Done when
A table of u per part (0.85 or less), stiffness, mass and clearances on the final solids, the mock-up files, the CAD list. End as ready: the CAD go is asked by the coordinator, not by parking.

## Size and budget
- Size: 4 agent-hours. Test budget: 5 min. Memory class: medium (solves on Winder). needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD, buying, the riser; a change he would see.
