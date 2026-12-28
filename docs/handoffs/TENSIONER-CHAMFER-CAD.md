# TENSIONER-CHAMFER-CAD: his chamfers are back on the Tensioner in his CAD

## Result (session 1, 2026-12-28)
Status: ready.
- **Saved in his CAD:** 0 errors and 0 warnings in `Tensioner`, `A. Handles` and `PX2` (Preload and Load), 288 parts, none moved. Of 263 CAD files only `Tensioner.SLDPRT` changed (SHA-256 d2e1e191...).
- **Shape:** 2.0 mm edge on both faces of both arms, fading to his 1.0 mm, which runs unbroken round the rest of the top; knob holes chamfered on all four edges; no pocket under the middle. 80.1 g (81.6 before), same outside box.
- **Saved part against solved part: 0.003 mm** (limit 0.02).
- **Check first: the solved shape is not the first design's STEP.** SolidWorks' chamfer comes out wider than that STEP on the four short climbs at the arms' root (up to 0.78 mm apart; 0.005 mm everywhere else), and none of its chamfer settings matches it. So SolidWorks' own shape was solved, same joint and method, before his file was touched. It passes with the same margins: **359 MPa, u 0.78 at 5050 N; 380 MPa, u 0.83 at 5350 N** (limit 391).
- Weak point, as before: the whole joint is solved on a light mesh (39 000 nodes), which reads 6-7 % high on the old part.
- Pictures: `docs/cad/TENSIONER-CHAMFER/cad_old_new.png`, `cad_whole_bow.png` (the bow is the 27 December export with this part swapped in). Change log beside them.
- Rework 1: the change record is now listed in `data/cad_snapshots/classification.json` (its absence failed `test_drift.py`); no CAD, number or test changed.
- **For CAD-RESYNC-BOW: `Tensioner` changed.** The twin still shows the old one.

## Numbers
MPa, simulated; limit 391 (0.85 x 460, 7075-T6). Submodels at 0.25 / 0.12 mm.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Rear corner, 5050 N: first design / **as drawn** | 359 / **359** (0.25 mm: 359) | 391 | **0.78** | simulated, two densities | `docs/dryfire/parts/chamfer.json` sub, cad_light |
| Rear corner, 5350 N: first design / **as drawn** | 381 / **380** (380) | 391 | **0.83** | simulated, two densities | same, cad_light_5350 |
| Root, rear end, 5050 / 5350 N | 297 / 315 | 391 | 0.65 / 0.68 | simulated, two densities | same |
| Root's front climb, 5050 / 5350 N | 195 / 207 | 391 | 0.42 / 0.45 | simulated, two densities | same |
| Where the pocket was, 5050 / 5350 N | 220 / 233 | 391 | 0.48 / 0.51 | simulated, two densities | same |
| Front edge just past the climb, 5050 / 5350 N | 210 / 213 | 391 | 0.46 / 0.46 | simulated, one density | same, whole, ends |
| Round the knob, 5050 / 5350 N | 300 / 317 | 391 | 0.65 / 0.69 | simulated, one density, light mesh | same, whole, joint |
| Line where the handle's grip begins, 5050 N | 403 on the line | | not a real stress: the face is held rigidly up to it (TENSIONER-CHAMFER, Numbers) | simulated | same, whole, away_from_joint |
| Normal shot, 1520 N, rear corner | 108 | 338 (fatigue) | 0.32 | simulated, scaled from the dry fire | same |
| Saved part to solved STEP, largest | 0.003 mm | 0.02 | | simulated | `docs/cad/TENSIONER-CHAMFER/distance.json` |
| First design's STEP to the drawn part: climbs / elsewhere | 0.78 / 0.005 mm | | | simulated | same |
| Inside corners a cutter cannot make exactly | 18 marks, 14 before | | 4 new: creases of 3 to 4.4 deg in the rear chamfer, where the climb starts and ends | simulated | `tools/inside_corners.py --axis y` |

Room to the sear (0.92 mm) and StopBlock98A (1.14 mm) stands: the drawn part has the same filled pocket there (`chamfer.json` clear).
Sketch, `edit_test` and `patch_audit` tables: `docs/cad/TENSIONER-CHAMFER/CHANGE_LOG.md`. Sketch_WideEdge: editable yes, agent standard yes; four named dimensions changed and came back; no "yes" row in `patch_audit`.

## Decisions
- 2026-12-28 Decided: draw the climbs as SolidWorks' chamfer makes them and solve that shape; alternative a swept cut per climb to copy the first STEP; why: one ordinary chamfer he can edit, and it carries the same load (rear corner 359 either way).
- 2026-12-28 Decided: rehearse on copies in this PC's SolidWorks; alternative wait for Winder; why: Winder's SolidWorks did not answer (11:38), and this task holds the CAD lane here, as SMALL-EDITS-CAD did. `tools/cad_rehearse.py` runs here only when Winder is marked away, so `apply.py` does its checks instead.
- 2026-12-28 Decided: solve here, not on Winder; why: six jobs waited there, and this case is measured at 1.6 GB.
- 2026-12-28 Decided: the edit script checks the top edge as one unbroken run of 43 edges, not by summed length; why: the API's length is wrong on some elliptic edges.
- 2026-12-28 Decided: PX2 and A. Handles are not saved; why: no change of their own, 0 errors.

## Next steps
None here. CAD-RESYNC-BOW: `Tensioner`.
