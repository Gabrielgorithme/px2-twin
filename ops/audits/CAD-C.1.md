# Audit CAD-C #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T10:15:47+01:00, branch `run2/CAD-C`.

**Verdict: PASS-WITH-NOTES.** I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

**Pin check.** I re-ran `docs/cad/CAD-C/pin_check.py` on `str03_pick_camD_30x5` and every number in the handoff's table came out the same:
- **While cocking:** 243.1 MPa worst case (E 40, mu 0.3, loose bound), against the 500 MPa limit.
- **End caps, hand at 150 N:** 370.0 MPa with the stop on the mid sliders; on the outer sliders the worst case over all four rows is 562.7 MPa. So the stop has to stay on the mid sliders, as built.
- **Other figures:** the caps react 962.8 N, the iglidur pressure is 963 / (2 × 5 × 4) = 24.1 MPa, and the pin reaches 500 MPa at about 785 N.

**Hand estimate.** I treated the pin as a simple beam over 20 mm with 443 N at the middle. That gives about 180 MPa. The twin's 243 MPa also counts friction and bending in both planes, so it is in the right range. Scaling the old Ø3 result by (3/5)³ gives about 288 MPa, close to STR-03's rough 293.

**Walls.** These check by plain geometry:
- slider boss: 4.75 − 2.5 = 2.25 mm
- midarm eye: 4.75 − 2.55 = 2.20 mm
- slot to plate bottom edge: 6.0 − 3.1 = 2.90 mm
- MidPlate2 relief: 0.5 mm clearance to the boss, 3.55 mm to the nut pivot bore
- The relief is centred on the pin's rear-stop position, B −183.52.

**SolidWorks, checked live:**
- **Rebuild:** opening PX2 shows only the old `MirrorA. Cam-3` warning. A. Slider and A. Arm show nothing wrong, and no feature errors in the changed parts.
- **Dimensions:**
  - slot 6.2, with the cap dimensions as logged
  - slider bore 5 and boss R4.75
  - notch round R1.5
  - midarm bore 5.1, eye 9.5, centre held at 21.0
  - 4.3x0 slider R3.05, bore 5, flange 8, offset 0.5
  - new pin file Ø5 with a Ø8 head
- **Materials:** SliderSpacer is now 7075-T6, Plate (SS).
- **Volumes:** all match the change log.
- **Components:** the rear 2x2 sliders use the `RearPin_D5` configuration, and the 5x33 pin and M5 spacer are in place.
- **Backup:** the zip was written at 08:29, before the first part save at 08:36. It holds 272 files.
- **Paths:** no file under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/` was touched.

**Notes (none blocks):**
1. In the handoff's §1 table, the E 40 / mu 0.3 row shows "562.7 max" in the outer-slider column. The value for that row is 553.1 MPa; 562.7 is the column's maximum, from the E 35 / mu 0.1 row.
2. Acceptance line 4 was handed on: the CableKnob, its screw and the Tensioner (640–687 N in STR-03) are left for AS-SIZE and CAD-A to size and build. The queue confirms CAD-A applies AS-SIZE's geometry, so this is reasonable. The cam's H1 boss passes (STR-14, 745 N). If you meant line 4 to be done in this task, it needs sending back.
3. One recorded fact cites `docs/cad/CAD-C.md` for MidPlate2's front face being 4.636 mm from the pin. That number is in the snapshot JSON and the handoff, not in that change log; the snapshot is the right source to cite.
4. The backup zip includes a SolidWorks lock file (`~$PlateSliderV3.SLDPRT`). It does no harm.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Handoff §1 table, E40 mu0.3 row: the outer-slider cell reads '562.7 max'; that row's value is 553.1 MPa (562.7 is the column max, from E35 mu0.1). Fix the cell label.",
    "Acceptance line 4 is passed to AS-SIZE/CAD-A for CableKnob, its screw and Tensioner (640-687 N). Reasonable: QUEUE has CAD-A apply AS-SIZE and the H1 boss passes per STR-14. Gabriel should confirm he meant it that way.",
    "Recorded fact cites docs/cad/CAD-C.md for MidPlate2's front face at 4.636 mm from the pin; the number is in the snapshot JSON (midplate2_relief.reason) and the handoff, not the change log. Cite the snapshot.",
    "The backup zip contains a SolidWorks lock file (Components/~$PlateSliderV3.SLDPRT); harmless, skip ~$ files next time."
  ],
  "summary": "Re-ran pin_check.py (all table values reproduced: 243.1 MPa cocking, 370.0 mid / 562.7 outer at the caps, 963 N, 24.1 MPa W300), hand-checked pin bending (~180 MPa simple beam) and every wall, and read SolidWorks live (PX2 rebuild: only the pre-existing MirrorA. Cam-3 warning; A. Slider/A. Arm clean; dims, materials, volumes, configs and components match the log; backup predates the edits). PASS-WITH-NOTES: one mislabelled table cell, a wrong file cited for one fact, and the deferred acceptance line 4."
}
```
