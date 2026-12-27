# HANDLE-CAD-PARTS: every new part of the folding handle is drawn and saved

## Result (session 2, 2026-12-27)
Status: ready.
- **All parts are saved: 23 new files, each 0 errors, every sketch fully defined with named dimensions.** New this session: HandleBoneLeft, HandleWoodRight, HandleWoodLeft (with the knurl), HandleCheekRight, HandleCheekLeft.
- **Nothing existing touched:** 177 files, same SHA-256 as before session 1; the 18 files of session 1 are unchanged too.
- **Pins, key slots, stop, seats, crank window are within 0.05 mm of the solved shape on both bones.** Two places elsewhere are not: the long link's outline (0.089 at the rim of its R2 hand edge) and the bow piece's bow face (0.061: the solved face is tilted 0.24 degrees, the CAD face follows the bow's own direction, so it was left).
- **The free surfaces are mostly, not fully, within 0.2 mm.** Over it: 3.7 % of the right bone's outside, 5.0 % of the left's, 2.9 % and 1.4 % of the cheeks', worst 0.5 to 0.7. On the bones that is the toe, the heel and the walnut border; the first two are proud by 0.24 to 0.34 and go when wood and metal are taken flush by hand.
- **Parts together, handle down:** no overlap but 0.2 mm3 on the woods' glue faces; key to bones 0.045, thumb lever 0.3 free through its whole swing.
- **For HANDLE-CAD-BODY:** the bow body needs the same lower surface as the cheeks (`FLOW` in `cheek.py`) and a pocket with their outline.

Check first: `docs/cad/HANDLE-CAD-PARTS/CHANGE_LOG.md`, `compare.json`, `fit.json`, `parts.png`.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source (`docs/cad/HANDLE-CAD-PARTS/`) |
|---|---|---|---|---|---|
| Both bones: pin bores / lever pin | 0.014 / 0.018 mm off | 0.05 | 0.032 | simulated, CAD triangles against the solved solid, 99.5 % of spots | `compare.json` |
| Both bones: key slot folded / down | 0.045 / 0.047 mm | 0.05 | 0.003 (widened on purpose, see Decisions) | same | same |
| Both bones: stop under the bow body / side plates' edge | 0.003 / 0.028 mm | 0.05 | 0.022 | same | same |
| Left bone: crank window / screw seats and holes | 0.013 / 0.018 mm | 0.05 | 0.032 | same | same |
| Left bone: thumb lever's pocket wall | 0.18 mm, worst 0.29 | touches nothing | 0.3 left free | same | same, `fit.json` |
| Side woods: floor on the bone / cheeks: floor | 0.037 / 0.051 mm, worst 0.13 / 0.55 (a feather edge) | glue faces | - | same | `compare.json` |
| Cheek outline below the joint line | 0.13 mm | glue joint, pocket not drawn yet | - | same | `cheek.py` |
| Bow piece: pin bores / seat / bow face | 0.015 / 0.009 / 0.061 mm | 0.05 | -0.011 (bow face) | same | `compare.json` |
| Long link: bores / outline | 0.033 / 0.089 mm worst | 0.05 | -0.039 (rim of the R2) | same | same |
| Key: wedges / crown / rod sides | 0.007 / 0.043 / 0.049 mm | 0.05 | 0.001 | same | same |
| Bones to key / middle wood / links and bow piece | 0.045 / 0.05 / 0.2 mm free | no overlap | - | same, handle down, key home and pulled | `fit.json` |
| Mass: right / left bone | 99.8 / 80.6 g | - | - | simulated, 7075-T6 | part files |
| Mass: right / left side wood; each cheek | 6.6 / 6.0; 1.1 to 1.2 g | - | - | simulated, 630 kg/m3 assumed | part files |

Volume, CAD against solved, mm3: bones 35526 / 34954 and 28668 / 28178 (hidden hollows are simpler and 1.8 less deep, so a little more metal); side woods 10401 / 10373 and 9599 / 9573; cheeks 1839 / 1823 and 1809 / 1795.
In `compare.json` the large values on the bones', side woods' and cheeks' outsides include the 0.7 deep joint line, which the solve has and the CAD leaves to a note. The percentages above were taken without it.
`patch_audit`: no "yes" row. `edit_test`: 19 of 19 clean on the new parts; right bone 4 of 5 (`Plate_T` needs `Outside_Y` moved with it). `flat_mill_check` left bone: 1 fail, the planned R0.75 floor.

## Decisions
- 12-27 Decided: parts carry the same named values, HandleLayout is where they are read together; alternative external references; why: no chain that breaks when a file moves.
- 12-27 Decided: pivots to 0.01 mm, all else round; alternative 0.05; why: they set the lock.
- 12-27 Decided: long link is one file, two configurations; alternative two files; why: only two edge rounds swap sides.
- 12-27 Decided: grip outside is a loft through 16 sections of five tangent arcs, six dimensions each; alternative spline outlines; why: no splines on machined parts, and it holds the solved surface within 0.3 (`grip_loft.py`, both sides).
- 12-27 Decided: the butt's round is one variable fillet (toe 2.7, side 7.6, heel 11; left bone heel 10, SolidWorks refuses 11 there); alternative R7 all round; why: R7 shortened the toe by 5 mm.
- 12-27 Decided: threaded holes are drawn at tap-drill size (M3 2.5, M5 4.2); alternative thread size; why: what he drills.
- 12-27 Decided: key slots 0.05 wider per side than the bars (0.04 off the solve); alternative the solve's 0.01; why: the key must slide.
- 12-27 Decided: right bone's top edge 0.5 lower over its whole width; alternative 0.5 on the outer layer only; why: one line, and the stop is the rear edge.
- 12-27 Decided: middle wood is a plain 8.3 plate with simpler windows, taken flush with the bones; alternative crowned edges; why: glued in and finished together.
- 12-27 Decided: ear-foot R3 of the bow piece runs on under the plate's foot; alternative a trimming cut; why: that cut is a patch; 0.85 mm or more free through the fold.
- 12-27 Decided: walnut is drawn with SolidWorks' Teak (630 kg/m3) and a note; alternative a new material; why: his material file must not change.
- 12-27 Decided: lever pin is a bought 6x20 dowel with M4 inner thread (DIN 7979); alternative tapping a plain one; why: hardened steel can't be tapped in the garage.
- 12-27 Decided: springs are drawn as their room only; why: not chosen yet (about 20 N home, 30 N pulled, assumed).
- 12-27 Decided: left bone is the same script with the signs turned plus its own cuts; alternative a mirrored part; why: five features differ and a mirror is a chain between files.
- 12-27 Decided: each side wood is one file with its two pieces; alternative four files; why: one grip surface, glued into the same bone.
- 12-27 Decided: knurl drawn as flat-bottomed grooves 1.5 wide with the 2 mm ball's depth and area; alternative round grooves; why: SolidWorks refused every round at their foot.
- 12-27 Decided: no "Light" configuration; why: a wood rebuilds in 2.2 s with the knurl, the spec's line is about 10 s.
- 12-27 Decided: the 0.7 deep line along wood and metal is in each wood's note, not drawn; alternative a cut in both parts; why: one pass over both after gluing.
- 12-27 Decided: cheek's flow into the grip is one cut lofted through 11 level sections of two arcs; alternative splines; why: named round values, reusable for the bow body.
- 12-27 Decided: lofted parts are compared through STEP and gmsh; alternative SolidWorks' STL; why: it crashed SolidWorks twice.
