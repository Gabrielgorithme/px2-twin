# HANDLE-MILL-BONES-2: inputs read, no plan yet

## Result (session 1, 2026-12-27)
Status: continue.
- Stopped at the coordinator's request, slot given to MILL-REACH. **Only reading was done: no plan, computation, solve or shape change exists yet.**
- Depth limits for a 4 mm cutter come from `docs/handles/fold/mill/reach/reach.json` (branch `run2/MILL-REACH` until merged), not from an assumed 20 mm reach. A 4 mm cutter in several passes mills any wider slot (coordinator, 12-27).
- Nothing was run on Winder or in SolidWorks. The branch of the other plan (HANDLE-MILL-BONES-1) was not read.

## Numbers
Read from existing files, not computed here.

| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Set-ups today, each bone | 3 (inside; outside on a plate; again with the walnut in) | fewer | - | plan on paper | `grip_a/DESIGN.md` part 5 |
| Blank today, each bone | 20 mm plate, 110 x 150 | - | - | plan on paper | same |
| Bone volume in the CAD, right / left | 35 526 / 28 668 mm3 | - | - | simulated (CAD) | `docs/handoffs/HANDLE-CAD-PARTS.md` |
| Highest u on the bones (knock, bar in the slot) | 261 MPa | 460 MPa, u 0.85 | 0.57 | simulated, two meshes | `grip_a/DESIGN.md` part 1 |
| Least gap, bones to side plates | 0.4 mm | touch | about 0.15 after tolerances | geometry; tolerances assumed | same, part 3 |

## Decisions
None yet.

## Next steps
1. Read `reach.json` first.
2. Geometry: meshes exported from the CAD are in `C:/PX2work/wt2/w3/scratch/cad/`: `HandleBoneRight.STL`, `HandleBoneLeft.stl`, `HandleWoodRight.stl`, `HandleWoodLeft.stl`, `HandleWoodMiddle.STL`. That is another worktree's scratch: copy them, and check their volumes against the CAD values above before use. Frame: origin at the top of the grip line, x front, z up along the grip, y sideways; right half is -y.
3. Shape facts read in `docs/cad/HANDLE-CAD-PARTS/bone.py` and `wood_side.py`:
   - Bone: inside face |y| 4.2, plate face 9.2, wood's deeper fields down to 6.2, side plates' pocket floor at 7.0 with R0.75. Outside is a loft (`grip_loft.py`), butt round toe 2.7, side 7.6, heel 11 (left 10).
   - Cut from the inside face in the CAD: weight hollows 5.8 deep, R3 corners, hidden, there for weight only. Also on that face: the edge rounds of the key slots (R1) and of the web (R1.5).
   - Through the plate: two 8 mm pins, 6 mm lever pin, three screws (left 5.0 clear with 9.1 seats, right tapped M5), both key slots (corners R2, R1.5 at the rear of the second), left bone's crank window.
   - Outside only: wood fields, plate pocket, left bone's lever pocket and head seats, the skin and the knurl.
4. Then the spec's steps 1 to 6, from the blank and the fixture. Questions not looked into yet: whether the hollows and inside edge rounds can go or move so that the inside needs little more than a flat face and holes; whether both halves fit one plate and one clamping per side; whether the walnut can be glued in without a set-up of its own.
5. Tools to reuse: `docs/handles/fold/easy_mill/check.py` for faces a cutter can't see (branch `run2/HANDLE-EASY-MILL`, not merged on 12-27); `grip_a/swing.py` for the fold; `grip_a/fe.py` (`grip_left`, `grip_right`, `tongue_down`, `side_*`, `lock_folded`, `arm_folded`) for any loaded spot that changes.
