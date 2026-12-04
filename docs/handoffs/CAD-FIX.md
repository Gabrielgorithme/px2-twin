# CAD-FIX handoff (sessions 1 and 2, both stopped: SolidWorks stopped answering on LimbClamp)

Change log: `docs/cad/CAD-FIX.md`. Backup: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-FIX_run2.zip`.

## Per defect
| Defect (`docs/cad/toolbox/defects_found.md`) | State |
|---|---|
| §1 LeftCam / MirrorLeftCam Fillet4 suppressed | **fixed and saved**: volume 5986.126 → 6170.655 mm³, concave R1.49 4 → 37, inventory_diff clean, zero errors |
| §2 LimbClamp end cap | not started (SolidWorks hang) |
| §3 PlateSliderV3 Fillet1 3 → 1 edges | not started |
| §3 Sear, NutV2, LeftCam Fillet8/9 | deliberate and logged by their tasks: nothing to do |
| §4 plate findings | CAD-R's scope (defects_found §4) |

## Validated number touched
- **Cam mass 16.82 → 17.34 g (+3.1 %, `measured` CAD).** Inputs that used 16.82 g (AS-SIZE, BAL moving masses, twin) are low by 0.52 g per cam. The groove geometry the string runs on is unchanged (see change log).

## For the next session
1. Open PX2 and check the in-context string parts after the cam change (errors, string lengths unchanged); snapshot both configurations.
2. LimbClamp end cap: the end wall (EndWall / EndWallLower, a −3 … 0) ends in a convex R2.55 half-circle tangent to the two slot walls at the open (spacer) end: tangent cusps no flat end mill reaches. Read the spacer's extent in a before choosing between a square end with R ≥ 1.1 corners and a full-width end wall.
3. Avoid `ShowNamedView2` / zoom with `fast=False` in a script: that call hung SolidWorks in this session.

## Session 2 (2026-12-04, round 2): end-cap geometry chosen, stopped on a second hang
- Backup for this round: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-FIX_run2_round2.zip` (03:51, after the cam save). **Nothing was edited or saved in session 2.**
- **Hang:** LimbClamp open alone. A read-only script (it read the equation list with `IEquationMgr.Equation(i)` / `Value(i)`, then called `inventory`) ran for more than 6 min. One core was busy, there was no dialog and the process showed "Not Responding". The same part hung session 1 on a view call. Its `inventory` took 9.9 s in session 1, so the equation-manager reads are the suspect. Avoid them, or test them first on a scratch copy (`copy_to_scratch`).
- **LimbClamp geometry read (`measured`, part frame, mm):** Sketch1 is on the y-z plane, extruded x 0…20 (x = a, z = w). The slot is 5.10 wide, y ±2.55, with the U-bottom R2.55 at z −12.45. The open end holds the spacer; its seat is R2.55 centred at z 12.45, and its legs end in R0.5 tips centred at (±2.05, 14.708), the lowest at z 14.208. EndWall is EndWallSketch (the slot stadium, R2.55 ends at z ±12.45) at x 0…3. EndWallLower uses the same sketch at x 17…20 (configuration Lower). Equations tie EndWallSketch D1/D2/D3 to Sketch1.
- **Why the end cap was there:** STR-08 T3, the positive axial stop. The limb end face bears on its x = 3 floor: 367 N worst (E 40, rear stop), 3.7 MPa.
- **The defect:** the cap's convex R2.55 top meets the two slot walls tangentially at z 12.45. The through-opening above it (x 0…3) therefore has two zero-angle tips that no end mill reaches.

## For the next session
1. Do not read equations through `IEquationMgr` on LimbClamp in a script (suspected cause of hang 2). Edit the EndWallSketch dimensions directly, then fix the equations through the UI or after a scratch-copy test.
2. **EndWallSketch edit (decided, below):** delete the top convex Arc1 (this removes D2 and D3 and their equations). Extend Line1 and Line2 (y ±2.55) up to z 13.95. Add two concave R2.0 arcs, centres (±0.55, 13.95), from (±2.55, 13.95) to (±0.55, 11.95). Add a horizontal top line at z 11.95. Relations: tangent and equal arcs, one R2.0 dimension, top line from origin 11.95 (equation `= (D1@Sketch1 - D2@Sketch1)/2 - 0.5`). Arc2 centre to origin 12.45 (equation `= (D1@Sketch1 - D2@Sketch1)/2`). Then `sketch_define`/`sketch_audit`, rebuild both configurations, `inventory_diff`, `flat_mill_check` x, and save. Rebuild MirrorLimbClamp and SDSliderTest\MirrorLimbClamp1. If the extrude refuses the tangent cusp at (±2.55, 13.95), fall back to a flat top at z 11.95 plus Fillet R2.0 features on the two top edges (one per configuration, as ExitEdgeR1.5 / ExitEdgeR1.5Lower).
3. Then: PlateSliderV3 check, the PX2 string and nothing-moved check (Preload and Load), STEP export, and the snapshot.
4. **PlateSliderV3 Fillet1 3 → 1 edges:** `docs/cad/CAD-C.md` line 17 does log it ("Fillet1 keeps only its upper corner edge (its rear-end round is now the sketch arc)"). `defects_found.md` §3 missed that line. What remains is to confirm in SolidWorks that the two old rear corners no longer exist.

## Decisions
1. **Fillet4 restored by unsuppressing it and dropping its dead face reference, not by a new fillet.** Alternative: a new fillet on the same edges. Rejected: DESIGN_LOCK §6 (edit the originating feature, no patch). The 14 edges are the intended ones (both adjacent faces from Cut-Sweep2 or Cut-Revolve2).
2. **The 0.30 mm lug steps and 0.02 mm groove-end edges are listed, not edited.** The cam is not a plate part (DESIGN_LOCK §6); they are cutter-formed in practice.
3. **Limb-tip end cap: square top at z 11.95 (0.5 below the slot-end arc centre) with concave R2.0 corners up the slot walls** (session 2, not yet drawn). Rejected alternatives:
   - an R1.1 corner: the opening is cut from the x = 20 face through the 5.1 slot, 20 deep, and a Ø2.2 cutter at that reach is L/D 9; R2.0 lets the slot's own Ø4 cutter make it (L/D 5);
   - a concave R2.55 top: it gives up more bearing for no gain;
   - a full-width wall up to the spacer: the spacer would have to be cut back 3 mm, and its M4 hole at x 4 would break out.

   Checked (`simulated`, hand geometry): clearance to the spacer legs 0.41 mm. Limb end-face bearing area 136.5 of 147.6 mm² (−7.6 %), so STR-08's 3.7 MPa rises to about 4.0 MPa. The wall's bending span (5.1 between the walls, 3.0 thick) is unchanged, so AS-SIZE row 64 (15 MPa, margin 18) stands. TIP-PIN's cross pin lies in x 3…20, which this edit does not touch.
4. **LimbClamp's other set-ups are listed, not redesigned.** The x set-up makes the profile, the slot and the end cap. The z set-up makes the R3.025 axle half-bore (Cut-Extrude1). The y set-up drills the Ø4.1 and Ø2.5 holes. All three are Gabriel's pre-Run-2 geometry (`defects_found.md` §2). No single orientation reaches the half-bore and the slot together, and LimbClamp is not on DESIGN_LOCK §6's plate or aluminium-part list ("list the corner, don't edit blindly"). The acceptance line's "no second set-up" is met for the end cap: it is cut in the x set-up that already makes the slot.
