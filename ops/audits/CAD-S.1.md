# Audit CAD-S #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T07:56:54+01:00, branch `run2/CAD-S`.

I'm passing CAD-S with notes. Nothing I checked would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked in SolidWorks, without saving anything:**
- **Sketch status and errors:**
  - Every in-scope sketch reads status 3. That covers all 8 SlotMaster sketches, MidPlateV2 Sketch1/3/7, OutPlateV2 Sketch1/9, IgliCoating Sketch1 and LinerRear, and PlateSliderV3 Sketch1, Sketch_FrontPinArm and Sketch_FrontPinBar. It also covers PlateArm Sketch1 and Sketch_StowClearance, PlateArm_ M Sketch1, and PlateMidarmV2 Sketch1/15.
  - Every edited part and derived child, and TriggerSpringSupport, has zero rebuild errors.
- **Volumes:** all 16 live part volumes match the snapshot to 1e-6 mm³.
- **Assembly:**
  - A. Slider has no errors.
  - PX2 (Load configuration) has only the MirrorA. Cam-3 warning, which was there before this task.
  - Concentric43/44/45 have no errors and sit on the R1.5 bore, coaxial with the dowel.
  - I did not switch configurations, so I did not re-run the Preload/Load transform comparison. I checked the snapshot's record of it ("moved": [] in both configurations).
- **Backup zip:** it exists with 179 files, testzip returns None, and the sha256 matches the log (c2d4541b…bfea). Its timestamp is 02:05, before every part save (03:01 to 03:15).

**Independent geometry checks:** I extracted the old SlotMaster from the backup and compared it with the new one in Python (shapely).
- **Unchanged sketches:** Slots, FrontOutline, PinPaths, FrontBolts, FrontBlock and MidRearRelief have identical coordinates before and after (difference 0.0).
- **Slots are not offsets of the pin path:** the end caps sit 1.45 mm past the path ends at both ends (front 169.76 vs 168.31, rear 218.157 vs 216.707), and the arc is R19.166 instead of 19.1. Decision 4's offset rebuild correctly did not apply.
- **SlotsMidOnly redraw:** it stays within 0.00999 mm of the old splines.
- **MidPocket:**
  - The new pocket stays within 0.18 mm of the old one everywhere (under the 0.2 mm limit).
  - Inside the plate material, the old pocket sticks out of the new one by at most 0.2 µm.
  - The wall to the slot was 1.9661 mm before and is 1.9663 mm now, so it did not drop. The bolt-hole wall is 2.115 mm.
- **Volume sanity:** the plate is 4.0 mm thick, so the 2.09 mm² of added pocket area removes about 8.4 mm³. The total change is −7.865 mm³, so the SlotsMidOnly redraw puts back about +0.5 mm³, which fits a redraw within 0.01 mm.
- **Cut-StowClearance:** it is a through-all cut in both directions, with faces from z −8.33 to +2.00 mm, and comes after the fillets and chamfers. This confirms the builder's evidence that it cannot fold into Sketch1 with an identical body.
- **Protected paths:** no file under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/` changed. The sketch_method doc changes are line endings only.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "MidPocket wall to the outer slot arc is 1.966 mm, under decision 5's 2.0 mm floor. I confirmed it was 1.9661 before and is 1.9663 now, so it did not drop. CAD-C must check it when the slots widen; it is flagged in docs/cad/CAD-S.md.",
    "CAD-S.md says the new pocket contains the old one with a largest outside point of 0.0007 mm. My sampling finds the old pocket reaching up to 0.03 mm past the new top line y=23.5, but above the plate edge (y=23.0), so only in air. Inside the material the overshoot is 0.2 um. Suggest rewording to 'contains it within the material'.",
    "Small volume changes outside the slot and MidPocket redraws: PlateSliderV3 +0.0017 mm3 (fold plus the 0.47 um corner snap) and PlateArm -0.000365 mm3 (R11.25 snap). Both come from decision-2 snaps under 0.001 mm and are reported, so they are allowed; the fold body is 'identical' only up to that snap.",
    "The acceptance asks for both safe patch features to be folded; Cut-StowClearance was not. The builder showed this with CAD evidence, which I confirmed (through-all cut, faces z -8.33..+2.00 mm, after the fillets and chamfers), and the handoff records it. Acceptable as a recorded rethink.",
    "Outside scope list A, PlateSliderV3 Sketch1 (fold target, allowed by decision 6) and Sketch7 (one dangling coincident re-attached, point unmoved) were edited. Sketch7 is still under-defined (status 2), as expected for Gabriel's sketch.",
    "The established fact cites the snapshot for 'end caps 1.45 mm past the path ends'. The snapshot holds the dimensions that give it (D6@Slots 169.76 vs D5@PinPaths 168.31), not the sentence itself; the sentence is in docs/cad/CAD-S.md."
  ],
  "summary": "In live SolidWorks: every in-scope sketch reads status 3, zero rebuild errors in edited and derived parts, volumes match the snapshot, Concentric43/44/45 are sound, the backup zip hash and timestamp check out. From the backup, the six untouched SlotMaster sketches are unchanged, Slots are not pin-path offsets (1.45 mm, R19.166), MidPocket grows at most 0.18 mm, and the 1.966 mm wall was there before. PASS-WITH-NOTES."
}
```
