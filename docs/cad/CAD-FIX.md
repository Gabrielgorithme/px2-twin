# CAD-FIX change log, session 1 (2026-12-04): cam groove fillets restored; stopped on a SolidWorks hang

Backup before the first edit (made by the orchestrator, checked: no PX2 part or assembly newer than it):
`OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-FIX_run2.zip`. Values are `measured` in SolidWorks 33.5 (nominal CAD).

## Done and saved

| Part | Feature | Change |
|---|---|---|
| LeftCam | Fillet4 (R1.49, 14 edges: concave corners of the primary string groove `Cut-Sweep2` and the H1 groove `Cut-Revolve2`) | **unsuppressed** with dependents (it had been suppressed by CAD-A's suppress/unsuppress probe of Cut-Revolve1, `defects_found.md` §1). Its stale face selection (1 face of the deleted `Cut-Sweep1`, read back as `None`) was **removed from the definition**: warning `swFeatureErrorFilletNoFace` (11) gone. No new feature, no sketch touched |
| LeftCam | result | What's Wrong empty, no feature error, no under-defined sketch. Volume 5986.126 → **6170.655 mm³**, mass 16.82 → **17.34 g** (7075-T6, 2810 kg/m³). Concave R1.49 faces 4 → **37**. `inventory_diff(before, after)`: clean (no line). Saved (`save_verified` ok) |
| MirrorLeftCam | (derived, rebuilt) | same: 6170.647 mm³, 17.34 g, 37 concave R1.49, zero errors. Saved |

Concave R1.49 count is 37, not the 58 before Run 2: the other 21 were on the old R28 cable groove (`Cut-Sweep1`), which CAD-A replaced by `Cut-Revolve3`; that groove carries its R1.49 corners in its own sketch (4 faces).

## Groove and string (checked)
- Strings and cables are Ø3.0 (TWIN-3, CAD-09). Grooves are 3.0 wide with R1.49 corners: 0.02 mm of flat bottom is left. A Ø3.0 cord seats on that flat with its centre 1.5 above the groove bottom, exactly where it sat on the square bottom (clearance to each corner arc 0.004 mm). So **the string and cable pitch radii, and the string path and lengths validated from CAD, do not change** (`measured` geometry; hand check).
- **Not yet checked:** PX2's in-context string parts (Load/Preload) follow cam edges. The groove's bottom corner edges are now fillet faces, so the string sketches must be rebuilt in PX2 and read for errors and for unchanged lengths. PX2 was not opened in this session.

## `flat_mill_check` on LeftCam (z set-up, list only: the cam is not a plate part, DESIGN_LOCK §6)
- 12 FAIL lines are Fillet4's R1.49 groove corners themselves: the grooves are cut with a form or ball cutter (as Cut-Revolve1/3's own R1.49 corners), which is the intended state.
- The four tiny sharp edges from the scan are still there and are listed, not edited: two 0.30 mm steps where the lug top (z 0.3) meets the primary lobe / H1 hub (already listed in CAD-A), and two 0.02 mm edges at the cable-groove ends (the 0.02 groove-bottom flat meeting the revolve's radial end faces; the cutter leaves the end rounded).

## Not done (SolidWorks hang)
At 2026-12-04, a view-orientation call on LimbClamp (`ShowNamedView2` + zoom) left SolidWorks not responding at one full CPU core with no dialog for more than 8 minutes. Per DESIGN_LOCK §6 the session stopped. LimbClamp was open, unchanged, unsaved by this task. Still to do: the limb-tip end cap, PlateSliderV3 Fillet1 confirmation, PX2 string check and nothing-moved check, STEP exports and snapshot.
