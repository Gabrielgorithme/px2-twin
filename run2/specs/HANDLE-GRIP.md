# HANDLE-GRIP: the grip Gabriel picked, solved for strength, with mock-up files

## Why
Gabriel, 12-26, after comparing four grips on the 3D page: "My pick : A with wood on top". Grip A: his first prototype's swept line, a polished metal band from the bow to the toe between two knurled walnut fields, walnut cheeks on the upper part. It is a drawing with hand sums only. This task gives it the same proof HANDLE-DESIGN-6 gave the old grip, on the same hinge. He gives the CAD go himself, later: nothing here touches his CAD.

## Changed on 12-26, 23:45: the hand goes up (read this first, it wins over the lines below)
Gabriel: "Last thing I'm worrying about is ergonomics with the trigger", then "pick the simpler option (I'm guessing changing the handle or folding mechanism since those are fresh and the trigger took weeks of studies to be validated)", for his own large hand only, "using creative ways if necessary". Two independent checks (`C:/PX2work/scratch/ergo/measure/REPORT.md`, `ergo/model/REPORT.md`) found the hand about 20 mm too low under the folding arm. The coordinator chose the simpler of two designs: **the whole folding handle 21 mm higher, the bow body 21 mm shorter** (`C:/PX2work/scratch/hinge_up/1/result/`: `NOTES.md` first, `solids/`, `handle.json`, `motion.json`). Everything below applies to THAT shape; `result_pick/` is superseded.
- Solve first: the bones beside the side plates (2.8 mm left over the new pocket, hand sum u 0.5), then the bow piece's ears and foot (new), the three M6 and the two cross M4 that are left in the shorter bow body, the key with its straight rod, the tongue, sideways.
- The lever now LIFTS to open. Check by hand sum that no push, squeeze or friction of a thumb opens it, down and folded, and that the 400 N knock doesn't.
- Least gaps there are 0.3 to 0.9 mm at the end stop: say what his milling tolerance (about 0.05 mm) and pin slack make of them, and open them up inside if they can touch.
- After any change of shape run `judge.py <folder>` in `C:/PX2work/scratch/ergo/model/` (read its checks and score, not its verdict word): 0 checks failed, both hands.
- HandleMiddle carries the tongue and needs 7075; the 12-07 BOM says 6061-T6: put it in the CAD list and the order list source.
- Mock-up files: the new shape, with the trigger as a fixed piece at its place, so he can feel the finger. The old ones in `scratch/grip/mockup/` move to a subfolder `old/`.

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
