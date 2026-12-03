# Audit CAD-B #1 — PASS-WITH-NOTES
Run 2, 2026-12-03T20:07:46+01:00, branch `run2/CAD-B`.

I'm passing CAD-B with notes: no blockers. The CAD matches STR-08 and AS-SIZE, and every rebuild error or warning left is either expected or was there before this branch.

**What I checked live in SolidWorks**
- **Files and backup:** the backup zip from 17:31 exists. The CAD files were last saved between 17:41 and 18:01, and nothing was changed after the commit. The newer "round2" zip from 19:25 is just a second backup. My checks did not save anything.
- **Retainer crown:** R 40 with the apex dimension 4.85 unchanged, 30.1 long, R 1 end blends, R 0.5 break on the outer end. Both derived retainers rebuild cleanly. Hand check: the blend tangent sits ±4.658 from the apex, giving a 6.69° front angle (STR-08 needs ≥ 5°). The tangent point is at s 20.00 (needs ≥ 18.83), and the sagitta at ±4 mm is 0.2005, as STR-08 gives.
- **Tip clamp, read from the part's faces:**
  - Slot 5.10, 17 deep; the end wall is 3.0, with a 147.4 mm² floor (a 5.1 × 30 stadium).
  - R 1.5 rounds on both walls at the exit. The axle-side wall is 3.0 (outer face moved out 1.0), the other wall is 2.0; that is AS-SIZE §3.4's +m wall.
  - The "Lower" configuration is the true opposite hand: floor at x 17 and the rounds at x 0, with no feature errors.
  - Material is 7075-T6 in both configurations. Spacer 5.10, limb tip straight 47.0.
- **Rebuild state:** A. Cam, A. Riser, A. Slider, A. Arm and A. Handles show zero errors. MirrorA. Cam has the two over-defined warnings the handoff names (Coincident20, Distance4). The PX2 string errors were already recorded by CAD-A2.
- **Interferences in Load:** crown against limb is 176.6 / 178.5 mm³, and the clamps against the limbs are 0 / 5.1 / 20.6 / 27.0. Both match the change log, so neither end wall touches a limb.

**Notes (nothing here blocks)**
1. The right-side wall screws are still the 12 mm mirror copies, too short for the 10.1 mm stack plus washer and nut. Until Gabriel's MirrorComponent1 repair, a parts list would be wrong on that side.
2. The blind slot is modelled as a 3.0 boss refilling a through-slot. The lock prefers editing the original feature, but the builder records why (rebuilding it would renumber the faces used by the mates and fillets), and the geometry is right.
3. Because the wall got thicker, the axle half-bore now cuts into it. Directly over the limb (w −15…−9) the wall is 2.175 thick at the bore. The tab around it makes that section stiffer than a plain 3.0 wall, so it's acceptable.
4. Already on record before this branch: TopCylLimbRetainer-2 sits exactly inside BottomCylLimbRetainer-1 at the lower-left limb.
5. STR-08 asks for an R 0.5 break on both crown ends; only the outer end has one. The builder's reason (the inner end runs into the R 2.6 floor fillet) is reasonable.
6. Preload crown squeeze reads 94.4 mm³. That is above a straight-limb estimate of about 74 mm³, and the 0.35 squeeze rests on the unchanged apex dimension rather than a direct measurement.
7. `MirrorLimbClamp1.SLDPRT` sits in the legacy `SDSliderTest` folder.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Right-side (MirrorA. Cam) wall screws are still MirrorM4x12 copies, too short for the 10.1 stack + washer + nut; a parts list taken before Gabriel's MirrorComponent1 repair is wrong on that side. Keep on the CAD-Z/Gabriel list.",
    "The blind slot is modelled as a 3.0 EndWall boss refilling a through-slot rather than a 17-deep pocket. DESIGN_LOCK s6 prefers editing the original feature; decision 3 justifies it (face renumbering for mates and fillets) and the geometry is correct (floor x 3.0 / 17.0 Lower, 147.4 mm2).",
    "With the tension wall at 3.0 the axle half-bore (r 3.025 at m 7.75) now cuts the wall's outer face: the ligament is 2.175 at x 10 over w -15...-9. Inside the thicker tab section this is stiffer than a plain 3.0 wall, so acceptable; CAD-Z may want to show it on the drawing.",
    "Already recorded before this branch: TopCylLimbRetainer-2 sits exactly inside BottomCylLimbRetainer-1 at the lower-left limb (3644.6 mm3, the whole Top part).",
    "MirrorA. Cam Coincident20 and Distance4 are over-defined warnings (error 46), as the handoff says; clear them in Gabriel's repair.",
    "STR-08 R4 asks for an R 0.5 break on both crown width-ends; only the outer one is drawn (the inner end runs into the R 2.6 floor fillet). The reason is reasonable.",
    "Preload crown x limb 94.4 mm3 is above a straight-limb estimate of about 74 mm3 (0.35 segment on R 40 x 30). Squeeze check (c) rests on the unchanged apex dimension 4.85, not a direct reading.",
    "SDSliderTest/MirrorLimbClamp1.SLDPRT sits in the legacy folder; tidy it when shop parts are named."
  ],
  "summary": "Live SolidWorks read: CAD files unchanged since 18:01 (after the 17:31 backup); retainer, LimbClamp (both configs), spacer and limb dimensions, faces and materials; per-subassembly feature and mate errors; crown and clamp interferences in Load. Hand checks of the crown (6.69 deg, s 20.0, sagitta 0.2005) and the clamp walls (3.0 tension / 2.0) match STR-08 and AS-SIZE. PASS-WITH-NOTES."
}
```
