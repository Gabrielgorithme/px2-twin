# HANDLE-CAD-ASM: the folding handle is in his assembly; one overlap comes from a part

## Result (session 2, 2026-12-27)
Status: ready. All CAD edits are saved and read back from disk; no CAD edit is left (don't replay the scripts).
- **In A. Handles:** old swivel handle out with its mates (files stay on disk), 37 components in. One angle, `Fold_A@Handle_Fold`, folds it: 6 = down, 118.75 = folded; `Handle_Limits` holds both ends. Configurations `Down` (was `Default`) and `Folded`; key, lever and crank follow.
- **Read back:** 0 rebuild errors, no mate in error: A. Handles down and folded, PX2 Load and Preload with the handle down and folded. Folding moves 28 handle parts, nothing else. On opening, PX2 shows the older `A. Slider-1` warning; one rebuild clears it.
- **Known fault, not a pass:** at its solved place the key overlaps HandleMiddle's tongue by 1.20 mm3 (bow body's rear face at 23.22 degrees, hinge solved on 23.0). No part changed; the CAD shows the key 0.75 mm less far in (`Key_Gap` 1.25; back to 0.5 when the bow piece is corrected).
- **Clearances:** nearest bow part 0.42 mm (solved 0.40). Real overlaps left: threads, springs in the key, rear spring in the middle wood 0.46 mm3, short link in the bow piece 0.095 mm3 at the folded stop, bones on their stop 0.04 mm3.
- **Cocking is for the folded handle.** Folded, the whole arm stays 10.9 mm clear. Handle down, the arm hits the grip about 96 degrees into its 132.7.
- Order list updated, nothing ordered; six rows still have no seller.

Check first: `docs/cad/HANDLE-CAD-ASM/CHANGE_LOG.md`, `clearances.json`.

## Numbers
| Quantity | Value | Limit / target | Margin | Label | Source |
|---|---|---|---|---|---|
| Rebuild errors, A. Handles Down / Folded; PX2 Load / Preload (both had errors before) | 0 / 0; 0 / 0 | 0 | - | simulated (CAD), read from disk | `CHANGE_LOG.md` |
| Cocking arm to folded handle / to left cheek; middle arm to left cheek | 36.5 / 10.9; 33.4 mm | 2 | 34 / 8.9; 31 | simulated (0 to 132.7 deg, steps of 4; middle arm a bound) | `clear_his.py`, `arm_rest.py` |
| Handle DOWN: arm first touches the grip; still 2 mm clear at | 96; 84 deg from rest | - | cock with it folded | simulated (steps of 3) | `arm_rest.py` |
| Triangle slivers (cheeks 0.88, pins in bow piece 0.34 and 0.23, woods 0.18, lever pin 0.04 mm3) | 0 on exact solids | 0 | - | simulated (CAD) | SolidWorks |
| Fold angle down / folded; pins A, B folded | 6 / 118.75 deg; (-337.26, -13.18), (-353.35, -17.07) | solved (-337.22, -13.28), (-353.28, -17.22) | 0.1-0.2 mm off (the 0.23 deg) | simulated (CAD) | `asm_fold.py` |
| Bones to side plates, down | 0.42 / 0.45 mm | 0.40 | +0.02 | simulated (triangles) | `clearances.json` |
| Woods, key to side plates | 0.45 / 0.55 mm | 0.50 | within 0.1 | simulated | same |
| Long links / set screw B to side plates | 0.86 / 1.04 mm | 0.81 / 1.02 | larger | simulated | same |
| Bones to MidPlateV2 | 0.71 mm | 0.51 | +0.20: outside the 0.1 mm rule, on the roomy side | simulated | same |
| Bones to HandleMiddle, down | 0.04 mm3, 0.01 mm deep | touching stop | - | simulated (CAD) | SolidWorks |
| Short link into bow piece, folded | 0.095 mm3 at 118.75; clear at 118.69 | 0 | stop and notch coincide | simulated | same |
| A. Handles mass (hidden master HandleStock, 43 g, counted in both) | 552 -> 734 g | - | +182 g | simulated (CAD), Teak for walnut | SolidWorks |
| Its centre of gravity, A. Handles frame | (19.7, -1.4, -28.2) -> (22.7, -0.8, -33.2) mm | - | 3 rearward, 5 lower | simulated (CAD) | SolidWorks |
| PX2 Preload, before -> down / folded | 1875 -> 2057 g; CoG (-217.5, 0.4, 11.0) -> (-223.3, 0.3, 7.7) / (-237.4, 0.3, 14.9) mm | - | +182 g | simulated (CAD) | `CHANGE_LOG.md` |
| Moved in PX2, Load / Preload | 0 / up to 0.010 mm (arm, slider) | 0.001 mm | Preload over: free play; his own file moves 0.06 by switching configuration | simulated (CAD), turn counted at 150 mm | `px2_edit.py` |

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
5. Right about `clr_mesh.py`; fixed (component's own bodies, HandleStock out). The result was not touched by it: `clear.py` uses the per-configuration meshes `HandleLinkLong_Right` and `HandleSpring_Rear`.
6. Added (`arm_turn` in `clear.py`); folded handle to the arm at least 36 mm in 3D (solved 20 in the side view), the left cheek on the bow body 10.9 mm, both at the rear stop (whole way since).
7. Kept both: the spec asks for limits. Quiet after save, close and reopen in PX2, both configurations (copies r1 and r2, 0 errors).
8. `Concentric21` was already suppressed and tied SliderBody_MidPlate2-1 to `M4x30-5`, a screw that no longer exists: it held nothing. In Load nothing moved without it.
Worth doing: rotation locked on all 18. Cheeks: floor on floor, 0 overlap; `Cheek*_Front`, side woods and springs stay as they are, since those parts get redrawn. The mate scripts replay start to finish (`run_asm.py`).

**Second review (Fable 5.2, end of session 2):** files, hashes, masses and clearances match. Taken: the arm with the handle down and the middle arm (`arm_rest.py`), the two small overlaps named in the Result, spacers and lever added to P46. Right bone 0.57 and left 1.52 mm from the outer plates: the two bones are different parts (99.8 and 80.6 g), both over the solved 0.5. For the redraw (its ideas, not checked here):
- Springs: 5 mm outside in rooms of 10 and 14 mm with 5.4 travel probably can't give 20 to 30 N; one room of 25 mm or more would.
- Both springs push on the middle wood; seat them on metal.
- Middle wood has 0.05 mm a side to the bones, next to a key with the same: walnut swells more. Give the wood 0.3 and let the spacers set the slot.
- Cheeks sit 0.024 mm from the bow piece: a real seat, or 0.2.
- Hold the hinge pins endwise in the bones: no flats to grind, fewer set screws.

## Decisions
- 12-27 Decided: the driving angle is at pin B, between bone and long link; the grip's own lean passes its folded value and comes back, so it can't drive.
- 12-27 Decided: the key follows by an equation, home at both ends, pulled 5.4 between.
- 12-27 Decided: key drawn where the tongue stops it, fault reported; alternatives: leave the overlap, or change the bow piece (left to the redraw, coordinator 12-27).
- 12-27 Decided: `Default` of A. Handles renamed `Down`; parts straight in A. Handles, no new subassembly.
- 12-27 Decided: the three M6x16 are new insertions of the same screw for the bow piece.

## Next steps
None for this task. For the coordinator, after the next CAD read: `python -m tools.cad_sync accept HandleStock HandleCheekLeft HandleCheekRight M4x30 M6x16 HandleSwivel TopHandle --by HANDLE-CAD-ASM` (not run here). To go back: `PX2_backup_2026-12-27_HANDLE-CAD-BODY_run2_round2.zip`; the zip with this task's name was made after the save.
