# HANDLE-CAD-ASM: the folding handle is in his assembly; one overlap comes from a part

## Result (session 1, 2026-12-27)
Status: continue. The last save (PX2.SLDASM) and the read-back from disk are open: Next steps 1 and 2.
- **In his CAD (A. Handles):** old swivel handle out with its mates (files stay on disk), 37 new parts in, 0 errors, no mate in error. One angle, `Fold_A@Handle_Fold`, folds it: 6 = down, 118.75 = folded; `Handle_Limits` refuses 125. Configurations `Down` (was `Default`) and `Folded`. The key follows the angle through one equation, lever and crank follow the key. 18 screws, pins and spacers have their rotation locked.
- **Known fault, not a pass:** at its solved place the key overlaps HandleMiddle's tongue by 1.20 mm3, about 0.04 mm deep on average. The bow body's rear face stands at 23.22 degrees, the hinge was solved on 23.0, and HandleBowPiece's face is square to its pins: the whole handle sits 0.23 degrees round. No part changed for it; the CAD shows the key 0.75 mm less far in, where the tongue would stop it (`Key_Gap` 1.25 instead of 0.5, `SEATED` in `asm_conf.py`; back to 0.5 when the bow piece is corrected).
- **Clearances:** 16 positions, limbs and strings latched and at rest: no other real overlap but threads and spring rooms. Triangles also show slivers of up to 0.3 mm3 on pins, woods and cheeks; SolidWorks' exact solids give 0 on the four such pairs tried. HandlePinShort in the bow piece (0.22) was not tried. Nearest bow part 0.42 mm (side plate, solved 0.40).
- Cheeks rounded R2 at the step, 0 overlap with the pocket (SolidWorks). HandleStock's Sketch16 gone, the three derived parts keep their volumes.
- Order list updated; nothing ordered.

Check first: `docs/cad/HANDLE-CAD-ASM/clearances.json`, then the bow piece's angle.

## Numbers
| Quantity | Value | Limit / target | Margin | Label | Source |
|---|---|---|---|---|---|
| Rebuild errors, A. Handles, Down / Folded | 0 / 0 | 0 | - | simulated (CAD) | `asm_conf.py` output |
| Fold angle down / folded; pins A, B folded | 6 / 118.75 deg; (-337.26, -13.18), (-353.35, -17.07) | solved (-337.22, -13.28), (-353.28, -17.22) | 0.1-0.2 mm off (the 0.23 deg) | simulated (CAD) | `asm_fold.py` |
| Bones to side plates, down | 0.42 / 0.45 mm | 0.40 | +0.02 | simulated (triangles) | `clearances.json` |
| Woods, key to side plates | 0.45 / 0.55 mm | 0.50 | within 0.1 | simulated | same |
| Long links / set screw B to side plates | 0.86 / 1.04 mm | 0.81 / 1.02 | larger | simulated | same |
| Bones to MidPlateV2 | 0.71 mm | 0.51 | +0.20: outside the 0.1 mm rule, on the roomy side | simulated | same |
| Bones to HandleMiddle, down | 0.04 mm3, 0.01 mm deep | touching stop | - | simulated (CAD) | SolidWorks |
| Short link into bow piece, folded | 0.095 mm3 at 118.75; clear at 118.69 | 0 | stop and notch coincide | simulated | same |
| A. Handles mass (hidden master HandleStock, 43 g, counted in both) | 552 -> 734 g | - | +182 g | simulated (CAD), Teak for walnut | SolidWorks |
| Its centre of gravity, A. Handles frame | (19.7, -1.4, -28.2) -> (22.7, -0.8, -33.2) mm | - | 3 rearward, 5 lower | simulated (CAD) | SolidWorks |
| PX2 before | 1875 g, CoG (-217.5, 0.4, 11.0) | - | after: not read yet | simulated (CAD) | `readback.py` |
| Moved, Load / Preload (rehearsal on copies) | 0 / up to 0.010 mm (arm, slider) | 0.001 mm | Preload over: free play; his own file moves 0.06 by switching configuration | simulated (CAD), turn counted at 150 mm | `px2_edit.py` |

**Cheeks, `sketch_quality`:** both parts editable yes, agent standard yes; Sketch_Step fully defined, 6 segments, 5 named dimensions. **`patch_audit`:** 0 patches in both.
| `edit_test` (copies) | Change | Right / left, mm3 | Errors | Came back |
|---|---|---|---|---|
| StepCorner_R@Sketch_Step | 2 -> 1.5 | +0.57 / +0.57 | 0 | yes |
| Step_Z@Sketch_Step | 8.7 -> 9.2 | +45.11 / +45.11 | 0 | yes |
| Floor_Y@Plane_Floor | 17.2 -> 17.4 | -31.91 / -30.65 | 0 | yes |

## What the assembly showed (for HANDLE-MILL-PLAN and the redrawn grip)
1. **Bow piece:** turn its bow face and M6 seats 0.22 degrees to the pin bores, then the key seats as solved.
2. **M5x20 grip screws: yes, they can bottom out.** 13.4 mm under the head (5.0 bone, 8.4 spacer) leaves 6.6 mm in a hole 7.0 deep. The last turns of a tapped hole have no full thread (about 1.2 mm, assumed).
3. **Key and springs once the middle wood is glued:** glued to both bones, the key does not come out by any straight pull. Glued to the right bone only, and the left bone unscrewed, the key lifts out sideways and the springs with it. So glue the wood to one bone. (Straight pulls only; the rear spring grazes by 0.5 mm3.)
4. **Set screw of pin A0:** its socket faces the bow piece, 0.33-0.39 mm away; no key fits. (That no other angle of the link frees it: the review's calculation, not repeated here.)
5. **All four hinge pins** can slide out sideways; only set screws and glue hold them.
6. **Folded end:** end stop and key notch come at the same angle; give one of them 0.2-0.3 mm.
7. **A. Handles sits at y -0.05 in PX2** (older than this task): side-plate gaps are 0.45 and 0.55.
8. **The long links' set screws** and the lever pin (blind in the right bone, pulled by its M4 thread) are reachable (the review's check).

## Fable review
1. Yes, measured here too: 23.22 against 23.0 degrees, 1.20 mm3. Reported as a fault.
2. Gap confirmed (0.33-0.39 mm); see point 4 above.
3. Yes: 0.095 mm3 at 118.75, clear at 118.69.
4. Yes, both.
5. Right about `clr_mesh.py`; fixed (component's own bodies, HandleStock out), not run again yet. The result was not touched by it: `clear.py` uses the per-configuration meshes `HandleLinkLong_Right` and `HandleSpring_Rear`.
6. Added (`arm_turn` in `clear.py`); first figure 10.9 mm to the left cheek at the rear stop; the run over the whole way, handle apart from the cheeks (solved 20), is Next step 3.
7. Kept both: the spec asks for limits. Quiet after save, close and reopen in PX2, both configurations (copies r1 and r2, 0 errors).
8. `Concentric21` was already suppressed and tied SliderBody_MidPlate2-1 to `M4x30-5`, a screw that no longer exists: it held nothing. In Load nothing moved without it.
Worth doing: rotation locked on all 18. Cheeks: floor on floor, 0 overlap; `Cheek*_Front`, side woods and springs stay as they are, since those parts get redrawn. The mate scripts replay start to finish (`run_asm.py`).

## Decisions
- 12-27 Decided: the driving angle is at pin B, between bone and long link; the grip's own lean passes its folded value and comes back, so it can't drive.
- 12-27 Decided: the key follows by an equation, home at both ends, pulled 5.4 between.
- 12-27 Decided: key drawn where the tongue stops it, fault reported; alternatives: leave the overlap, or change the bow piece (left to the redraw, coordinator 12-27).
- 12-27 Decided: `Default` of A. Handles renamed `Down`; parts straight in A. Handles, no new subassembly.
- 12-27 Decided: the three M6x16 are new insertions of the same screw for the bow piece.

## Next steps
1. **PX2.SLDASM first.** `px2_edit.py` was still running on his file when this was written (SolidWorks slow, PC at 100 %). It sets the handle to `Down` in Load and Preload, drops `Concentric21` and saves by itself. Compare PX2.SLDASM with `scratch/hash_before.json`: changed = saved. Unchanged = run it again: `state["asm_root"]` as below, `state["asm_save"] = True`, `state["px2_try"] = False`, `state["px2_before"]` / `["px2_out"]` = `scratch/px2_before.json` / `scratch/px2_his.json`. Until then PX2 names a configuration (`Default`) that A. Handles no longer has. Everything else (cheeks, A. Handles, HandleStock) is saved: don't replay those.
2. In SolidWorks, saves nothing: `state["asm_root"] = r"C:\Users\gabri\OneDrive\PX2"`, then `readback.py` (errors, mates, masses, hashes against `scratch/hash_before.json` -> `scratch/readback.json`). Then tell the coordinator "SolidWorks free".
3. Outside: `clear_his.py` (down position from his saved file `scratch/px2_his.json`, arm's whole way, merged into `clearances.json`); `picture.py` (the card for Gabriel).
4. Records: `data/cad_snapshots/2026-12-27_HANDLE-CAD-ASM.json` with its line in `classification.json`; `docs/cad/HANDLE-CAD-ASM/CHANGE_LOG.md`, naming the backup `PX2_backup_2026-12-27_HANDLE-CAD-BODY_run2_round2.zip` (tested, matches all files before the edit).
5. For the coordinator, after the next CAD read: `python -m tools.cad_sync accept HandleStock HandleCheekLeft HandleCheekRight M4x30 M6x16 HandleSwivel TopHandle --by HANDLE-CAD-ASM`. Not run here.
6. Targeted tests: not run.
