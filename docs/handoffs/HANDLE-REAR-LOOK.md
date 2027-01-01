# HANDLE-REAR-LOOK: rear of the folding handle reshaped as one (in progress, no shape drawn yet)

## Result (session 1, 2027-01-01)
Status: continue. Stopped by a restart of the run. Groundwork done, **no shape drawn, nothing sent to the coordinator yet**. No CAD file, no twin file touched.
- **Gabriel's four marked pictures come first:** main's spec, section "His marks on four pictures" (ae189564f); pictures in `C:/PX2work/scratch/handle_rear/mark*.png`. Every shape must clear all four.
- **The bow piece's lower outer ends are nearly idle:** at most 56 MPa there, u 0.12, typical 2 to 13 MPa, in all saved cases (simulated, one density, old solves). Cocking is not among those cases. The hard spots are round the outer screw at the top edge (274 MPa on the coarse mesh, 262 fine). The low edge does press on the bow when the handle is knocked down or turned, so cutting the ends shortens that lever: solve again before promising a strength.
- **The empty space is free to fill:** in the fold (47 positions, sections at 8 widths, coarse look, not an exact check) nothing passes outside the grip half between x about -313 and -290, from the handle side's low curve down to z about -9. Long links sweep back of x about -314.5 (|y| 9.4 to 14.4); the key's ends stay under z about -10.5.
- **Why it looks broken (read in CAD sections):** the bow piece is 20.3 half-wide, the handle behind it 23.5, so there is a 3.2 ledge (mark 4). The handle side's underside is a wavy loft that climbs from z -3 to about 4.5 at the rear while the grip half stays flat at z 0 and drops to -9 outside |y| 7 (marks 1, 3).

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Outer ends, low (|y| over 10, more than 7 below the screw): highest | 56 MPa | 460 | 0.12 | simulated, one density | `docs/fe/handle_rear/work_map.json` |
| Same, typical (median, worst case) | 13 MPa | 460 | 0.03 | same | same |
| Round the outer screw: highest | 262 MPa | 460 | 0.57 | simulated, two meshes (HANDLE-LOOK) | same |
| CAD STEPs against the twin's mesh, 13 parts | 0.0 mm at the corners | 0.05 | - | simulated, geometry | `docs/handles/rear/reg.py` |

## Decisions
- 01-01 Decided: geometry is today's STEP export (`C:/PX2work/wt2/w6/scratch/step`, copied to `scratch/rear/step`), placed with the 12-28 `places.json`; it matches mesh set `px2_2027-01-01`. Middle plate: the trimmed one from branch `run2/PLATE-TRIM-CAD`.
- 01-01 Decided: shapes drawn with build123d in `scratch/ocp` (`pip install --target scratch/ocp build123d`, `PYTHONPATH=scratch/ocp`); the shared venv is unchanged. First import takes 40 s.

## Next steps
1. Mark 2 is **not identified yet**. Candidates, unchecked: rear corner of `HandleMiddle` at (-315, 0), the lip of `HandleBoneLeft`. Find it, say if his cutters reach it, redraw it.
2. Draw quick solids of three characters and look at them in `view.py`:
   - **Shoulder:** the grip halves swell outward up to the handle sides' own curve, 0.4 seam; the bow piece's low ends are cut along the same curve.
   - **Straight line:** the handle sides and cheeks go straight back at z -3; one straight seam from trigger to rear; the bow piece ends at that height.
   - **Slim tail:** the bow piece's ends shrink to round bosses about the outer screws that run into the arm; the handle sides' clean rear face shows below.
   - For all: bow piece plate as the handle's end cap, same outline as the handle's rear face (half-width 23.5), so the 3.2 ledge goes. Check the riser above it. The wood tip at (-293, -3 to -8) ends on the seam line.
3. Send STEPs, transforms and one picture to COORDINATOR **before** any long solve. Then steps 5 to 7 of the spec (exact fold, reach, solves, card, `CAD.md`).

Scripts, run from the worktree root, in `docs/handles/rear/`: `cache.py` (twin meshes near the handle into `scratch/rear/m/scene.pkl`, run first), `view.py OUT his,mark4,behind,seam [folder of STLs named as parts] [code]`, `room.py OUT` (free room over the fold), `sect.py`, `sect2.py` (sections), `reg.py` (STEP against twin), `kin.py` (the fold's positions, in frame B). `scratch/` stays in this worktree: `scratch/rear/step` (STEPs), `scratch/rear/m/MidPlate2.stl` (trimmed plate).
Not yet done: the motion in `kin.py` compared with the Folded places in `places.json`.
