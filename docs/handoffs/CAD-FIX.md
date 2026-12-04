# CAD-FIX handoff (done in session 3; sessions 1 and 2 stopped on SolidWorks hangs)

Change log with before/after evidence: `docs/cad/CAD-FIX.md`. Snapshot: `data/cad_snapshots/2026-12-04_CAD-FIX_fixes.json`.
Backups: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-FIX_run2.zip` (before the first edit) and `..._run2_round3.zip` (before the end-cap edit).

## Per defect
| Defect (`docs/cad/toolbox/defects_found.md`) | State |
|---|---|
| §1 LeftCam / MirrorLeftCam Fillet4 suppressed | **fixed, saved** (session 1): Fillet4 unsuppressed, dead face reference dropped. 5986.126 → 6170.655 mm³, concave R1.49 faces 4 → 37, `inventory_diff` clean, zero errors |
| §2 LimbClamp end cap (convex round between two walls) | **fixed, saved** (session 3): `EndWallSketch` top is now flat at z 11.95 with concave R2.0 corners. 4542.335 → 4509.193 mm³, zero errors in Default and Lower, sketch fully defined. MirrorLimbClamp and `SDSliderTest\MirrorLimbClamp1` rebuilt and saved |
| §2 LimbClamp x + z (+ y holes) set-ups | listed, not redesigned (decision 4): pre-Run-2 geometry |
| §3 PlateSliderV3 Fillet1 3 → 1 edges | **checked, nothing to fix**: the rear corners it rounded are gone (R4.75 end arc, CAD-C line 17) |
| §3 Sear, NutV2, LeftCam Fillet8/9 | deliberate and logged by their tasks |
| §4 plate findings | CAD-R's scope |
| Gabriel's own parts (`MirrorA. Cam` repair, `PlateMidarmV2` stow relief, the `SDSliderTest` experiments) | untouched. `SDSliderTest\MirrorLimbClamp1` is the SolidWorks-written mirror of LimbClamp used in PX2 (CAD-B), only rebuilt |

## Checks after the edits (`measured`)
- PX2 Load and Preload, force-rebuilt with the new parts: **nothing moved** (224 components, 1e-7). In Preload, MirrorComponent1 re-created four mirrored M4x12 screws under new instance numbers at the same place.
- String and cable path sketch lengths unchanged to 0.0001 mm in both configurations (Load primary 351.2656, Preload primary 372.6741 mm). What's Wrong lists identical to CAD-D4's (CAD-A3's string errors). PX2 closed unsaved.
- STEP: `OneDrive\PX2\STEP\LimbClamp.step`, `LeftCam.step`, exported after the last saves.

## Validated numbers touched
- **Cam mass 16.82 → 17.34 g (+3.1 %, `measured` CAD).** Inputs that used 16.82 g (AS-SIZE, BAL moving masses, twin) are low by 0.52 g per cam. The string and cable pitch radii and path lengths do not change.
- **Limb-tip end-cap bearing (STR-08 T3): floor area 147.6 → 136.5 mm², 2.49 → 2.69 MPa at 367 N** (`simulated` load, hand geometry; margin about 100 to 276 MPa). The CAD limb is 30 mm wide and fills the slot stadium, so the floor is the bearing face. STR-08's 3.7 MPa, AS-SIZE row 65 and the twin use 100 mm² (a 20 mm strip): that check is not changed by this edit and stays the conservative one (136.5 > 100 mm²). The wall bending (AS-SIZE row 64, 15 MPa, margin 18) is unchanged. LimbClamp mass 12.764 → 12.671 g (`measured`).

## Detectors on LimbClamp (session 4, scratch copies, `measured`)
`flat_mill_check(d, "all")` and `inventory` ran on scratch copies of the round-3 backup (`old_`) and the saved part (`new_`) in `C:\PX2work\cad_scratch`. No hang, live files not opened.
- **x set-up (best axis, the one that cuts the slot and the cap): 1 FAIL before, 1 FAIL after**, the same pre-existing R3.025 axle half-bore (`Cut-Extrude1`). Zero new defects there.
- y set-up 3 -> 6 FAIL lines, z 2 -> 5. The new lines are the two R2.0 cap corners (axis along x, so not along y or z), which is expected in a set-up the cap does not use. The y list also has one "sharp internal corner, 1.10 mm" at x 3, z 11.95. That one is a checker false positive: its two faces are the cap's +x bearing face (136.4 mm2) and the +z flat top (3.3 mm2), so the edge is convex (the solid is at x < 3, z < 11.95).
- `inventory_diff(old, new)`: `convex R2.550 faces 1 -> 0` only. Reverse diff: +1 plane, +1 cylinder, +2 concave R2.000. Every line is intended.
- `part_check(new)`: clean, 4509.193 mm3, 12.671 g, 7075-T6, no under-defined sketch.

## Decisions
1. **Fillet4 restored by unsuppressing it and dropping its dead face reference, not by a new fillet.** Alternative: a new fillet on the same edges. Rejected: DESIGN_LOCK §6 (edit the originating feature, no patch). The 14 edges are the intended ones (both adjacent faces from Cut-Sweep2 or Cut-Revolve2).
2. **The 0.30 mm lug steps and 0.02 mm groove-end edges are listed, not edited.** The cam is not a plate part (DESIGN_LOCK §6); they are cutter-formed in practice.
3. **Limb-tip end cap: square top at z 11.95 (0.5 below the slot-end arc centre) with concave R2.0 corners up the slot walls** (session 2, not yet drawn). Rejected alternatives:
   - an R1.1 corner: the opening is cut from the x = 20 face through the 5.1 slot, 20 deep, and a Ø2.2 cutter at that reach is L/D 9; R2.0 lets the slot's own Ø4 cutter make it (L/D 5);
   - a concave R2.55 top: it gives up more bearing for no gain;
   - a full-width wall up to the spacer: the spacer would have to be cut back 3 mm, and its M4 hole at x 4 would break out.

   Checked (`simulated`, hand geometry): clearance to the spacer legs 0.41 mm. Limb end-face bearing area 136.5 of 147.6 mm² (−7.6 %): at 367 N, 2.49 → 2.69 MPa (the 30 mm CAD limb covers the whole floor). STR-08's 3.7 MPa is on 100 mm² (20 mm strip), which this edit does not change. The wall's bending span (5.1 between the walls, 3.0 thick) is unchanged, so AS-SIZE row 64 (15 MPa, margin 18) stands. TIP-PIN's cross pin lies in x 3…20, which this edit does not touch.
4. **LimbClamp's other set-ups are listed, not redesigned.** The x set-up makes the profile, the slot and the end cap. The z set-up makes the R3.025 axle half-bore (Cut-Extrude1). The y set-up drills the Ø4.1 and Ø2.5 holes. All three are Gabriel's pre-Run-2 geometry (`defects_found.md` §2). No single orientation reaches the half-bore and the slot together, and LimbClamp is not on DESIGN_LOCK §6's plate or aluminium-part list ("list the corner, don't edit blindly"). The acceptance line's "no second set-up" is met for the end cap: it is cut in the x set-up that already makes the slot.
5. **Kept the old top arc as construction instead of deleting it** (session 3). Alternative: delete it with its D2 dimension, as planned in session 2. Rejected: D2 is driven by an equation, and editing equations by script on LimbClamp was the suspected cause of hang 2. As construction, Arc2 keeps D2 and its equation, and the new top is dimensioned 0.5 below its centre, so the cap still follows the slot length. The wall lines got short collinear extensions (Line3/Line4) instead of being stretched, for the same reason (no relation deleted).
6. **PX2 not saved after the check rebuild.** Alternative: save it as CAD-D4 did. Rejected: the force rebuild marks about 100 files dirty, including Gabriel's parts, for no geometric change; the edited parts are saved and the assembly rebuilds on open. The only side effect is the Preload mirrored-screw instance numbers, which MirrorComponent1 regenerates on every rebuild anyway.
7. **`SDSliderTest\MirrorLimbClamp1` rebuilt and saved.** It is not one of Gabriel's experiments: SolidWorks wrote it for PX2's MirrorComponent1 (CAD-B) and PX2 uses it at the lower right. Leaving it stale would put the old end cap on that clamp.
