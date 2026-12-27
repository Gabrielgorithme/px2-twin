# HANDLE-CAD-PARTS: the hinge, the lock, the right side and the middle wood are drawn; left side, side woods and cheeks remain

## Result (session 1, 2026-12-27)
Status: continue.
- **Saved as 18 new files, each 0 errors, every sketch fully defined with named dimensions:** `Components/` HandleLayout, HandleBowPiece, HandleLinkShort, HandleLinkLong (Left/Right configurations), HandleKey, HandleLever, HandleBoneRight, HandleWoodMiddle, HandleSpacer, HandlePinShort, HandlePinLong, HandleSpring (its room only); `Fasteners/` two dowels, two M3 set screws, M4x6, M5x20.
- **Nothing existing touched:** 177 files, same SHA-256 before and after.
- **Carrying faces within 0.05 mm of the solved shape**, except: the long link's outline 0.089 at the rim of its R2 hand edge, the bow piece's outer face 0.061 (a 0.1 step solved there) and 0.058 at one end of its room.
- **Not met yet: the 0.2 mm on free grip surfaces.** Right bone: 87 % of its outside is within 0.2, 97 % within 0.5, worst 0.99 (butt round, toe, walnut border). Middle wood: worst 0.35 at front and back, which are taken flush with the bones.
- **HandleBoneRight's key slots were widened last** (7.0 to 7.1 and 5.6 to 5.7 high, so that the key slides), saved, read back from disk, 0 errors. **`compare.json` and `fit.json` were made just before that:** the triangle export of the final file crashed SolidWorks twice (12:38 and 12:41, STL translator). The slots' new places come from the dimensions, not from a comparison.
- **Missing:** left bone, left and right wood with the knurl, two cheeks.

Check first: `docs/cad/HANDLE-CAD-PARTS/CHANGE_LOG.md` (sketch tables, edit tests, patch audit, milling), `compare.json`, `parts.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source (`docs/cad/HANDLE-CAD-PARTS/`) |
|---|---|---|---|---|---|
| Right bone: pin bores / lever pin | 0.013 / 0.019 mm off | 0.05 | 0.03 | simulated, CAD triangles against the solved solid | `compare.json` |
| Right bone: key slots before the widening / stop under the bow body / side plates' edge | 0.017 / 0.003 / 0.022 mm | 0.05 | 0.028 | same | same |
| Bow piece: pin bores / seat / bow face | 0.015 / 0.009 / 0.061 mm | 0.05 | -0.011 (bow face) | same | same |
| Bow piece: walls of its room / ears' sides | 0.058 / 0.020 mm | 0.05 | -0.008 | same | same |
| Short link: bores / outline | 0.033 / 0.015 mm | 0.05 | 0.017 | same | same |
| Long link: bores / outline | 0.033 / 0.089 mm | 0.05 | -0.039 (rim of the R2) | same | same |
| Key: wedges / crown / rod sides | 0.007 / 0.043 / 0.049 mm | 0.05 | 0.001 | same | same |
| Lever pin bores | 0.004 mm | 0.05 | 0.046 | same | same |
| Right bone's key slots as saved now, off the solved 3.51 half height | 0.04 mm | 0.05 | 0.01 | from the saved dimensions, not compared | `bone_right.py` |
| Right bone to key, each side | 0.05 mm | slides | - | from the saved dimensions; before the widening they touched (`fit.json`) | same |
| Right bone to links / bow piece / middle wood, handle down | 0.2 / 0.2 / 0.05 mm | no overlap | - | same | `fit.json` |
| Mass: right bone / bow piece / long link / short link / key / lever | 99.8 / 49.7 / 9.5 / 7.0 / 8.6 / 2.6 g | - | - | simulated, 7075-T6 | part files |

Volume, CAD against solved: right bone 35526 / 34954 mm3 (its hidden hollows are simpler and 1.8 less deep), middle wood 32464 / 32398, bow piece 17685 / 17659.
`patch_audit`: no "yes" row. `edit_test`: 20 of 20 clean on the other parts; right bone 4 of 5, `Plate_T` needs `Outside_Y` moved with it.

## Decisions
- 12-27 Decided: parts carry the same named values, HandleLayout is where they are read together; alternative external references; why: no chain that breaks when a file moves.
- 12-27 Decided: pivots to 0.01 mm, all else round; alternative 0.05; why: they set the lock.
- 12-27 Decided: long link is one file, two configurations; alternative two files; why: only two edge rounds swap sides.
- 12-27 Decided: grip outside is a loft through 16 sections of five tangent arcs, six dimensions each; alternative spline outlines; why: no splines on machined parts, and it holds the solved surface within 0.3 (`grip_loft.py`, both sides).
- 12-27 Decided: the butt's round is one variable fillet (toe 2.7, side 7.6, heel 11); alternative R7 all round; why: R7 shortened the toe by 5 mm.
- 12-27 Decided: threaded holes are drawn at tap-drill size (M3 2.5, M5 4.2); alternative thread size; why: what he drills.
- 12-27 Decided: key slots 0.05 wider per side than the bars (0.04 off the solve); alternative the solve's 0.01; why: the key must slide.
- 12-27 Decided: right bone's top edge 0.5 lower over its whole width; alternative 0.5 on the outer layer only; why: one line, and the stop is the rear edge.
- 12-27 Decided: middle wood is a plain 8.3 plate with simpler windows, taken flush with the bones; alternative crowned edges; why: glued in and finished together.
- 12-27 Decided: ear-foot R3 of the bow piece runs on under the plate's foot; alternative a trimming cut; why: that cut is a patch; 0.85 mm or more free through the fold.
- 12-27 Decided: walnut is drawn with SolidWorks' Teak (630 kg/m3) and a note; alternative a new material; why: his material file must not change.
- 12-27 Decided: lever pin is a bought 6x20 dowel with M4 inner thread (DIN 7979); alternative tapping a plain one; why: hardened steel can't be tapped in the garage.
- 12-27 Decided: springs are drawn as their room only; why: not chosen yet (about 20 N home, 30 N pulled, assumed).

## Next steps
1. **Triangles of the saved right bone**: `stl()` in `common.py` (deviation 0.004 mm, 5 degrees) crashed SolidWorks twice on this file. Try a coarser setting (0.01 mm, 10 degrees) on a copy, alone in its own call after a save, or a STEP to scratch meshed with gmsh. Then `compare.py HandleBoneRight -c` and `fit.py`. A lock file `~$HandleBoneRight.SLDPRT` from the crash lies in Components.
2. **Left bone** (about 1 h): copy `bone_right.py` with `half_grip(1)` and the signs turned. Extra on this side: crank window, thumb lever's pocket, scoop R16, three screw-head seats 9.1, metal round the lever (its own walnut border, `leaves(1)` in `grip_a.py`); screws 5.0 through instead of 4.2.
3. **Left and right wood, two cheeks** (own session): `half_grip` cut by the same field borders; knurl as its last named group, off in a "Light" configuration. Cheeks need the bow body's outside: best with HANDLE-CAD-BODY.
4. Bring the right bone's toe and border under 0.2, then the final picture (`picture.py`).
- `state["stop"] = "<feature>"` stops a script with the part open. `state["handle_out"]` = Components folder installs; without it files go to `C:/PX2work/sw_jobs/HANDLE-CAD-PARTS`. Save and verify before any STL export, and give a new part its name before closing it (`finish()` in `common.py` still exports in the same call). An installed file is never overwritten by the scripts: correct it in place.
- Solved solids: `C:/PX2work/wt2/w5/scratch/handle_grip/{final,solids}` (the spec's path is empty); copies in this worktree's `scratch/ref/`.
