# CAD-D3 handoff: trigger halves with the finger groove, release block and recess (2026-12-03)

Status: **ready**. TriggerLeft/TriggerRight carry TRIG-FIX's pad, web and clearance outline, TRIG-CHK1's groove on the
CAD R26 edge and TRIG-MFG design A's block recess (|y| 3.50, R0.60 K fillet, 45° chamfer, Ø1 × 1.20 flat-bottom dowel
holes). New parts: TriggerReleaseBlock (O1 spec, 7.0 wide, Ø1.05 hole) and TriggerBlockDowel (Ø1 × 9.30). Zero rebuild
errors in the four parts, every sketch fully defined, nothing outside the trigger moved. Change log and CAD-D4 items:
`docs/cad/CAD-D3.md`.

## Decisions

1. **Trigger rest pose = the CAD's as-built pose (φ 1.5346°). The latch features are placed in frame B on the CAD
   lever.**
   - What I found: the TRIG-FIX generator's lever is the CAD lever rotated −2.95° (it came from the 11-29 STEP
     study). That is why the table's front edge runs 1.3–1.6 behind R26 at the groove.
   - Alternative: rotate the lever to the generator pose. The R26 edge would then move off TRIG-CHK1's coordinates,
     and the tip would swing about 2.5 mm toward the grip.
   - Why this one: TRIG-CHK1's groove and CAD-D decision 6 are defined on the as-built R26. Re-running the generator
     with the CAD lever gives identical pad, block, web and clearance cuts (symmetric difference 0 in the latch box).
     Only the lobe top and the R26/web junction differ. It changes the least.
2. **Part origin = TRIG-FIX pivot (−215.89, 6.0)**; the CAD pivot is −215.8867.
   - The groove moved −0.0032 in x with the R26 centre. That is negligible for R8: the along-x arms depend on z only
     (TRIG-CHK1 §6.1).
   - CAD-D4 sets the bores.
3. **Cheek band (|y| 3.50–5.25) over the block.**
   - The edge is the block outline offset 0.15 (spine, R1.35, R5.85) up to the R5.85 apex. From there it follows the
     7075 face plane v 1.85, tangent.
   - Alternative: the offset arc running down into TRIG-MFG's chamfer. That makes a 61° internal V-notch, and an R1.1
     blend does not fit in the 0.33 chamfer.
   - Cost: the cheek stands at most 0.06 above the block face at u 3.47–3.74, below the contact zone and at
     |y| > 3.5, where no roller, axle or fork wall goes. The dowel cheek ligament only grows.
   - The chamfer exists in the recess band only.
4. **Chamfer as TRIG-MFG's drawing table:** 45° from the end wall at v 1.60 to the face plane v 1.85.
   - Alternative: block_geom's triangle (v 1.60 → 1.95 at 49°).
   - The handoff's table governs the drawing. The corner is unloaded (end-wall load sits on v 0.6–1.6).
5. **Internal corners.**
   - The four generator R1.05 corners stay (TRIG-MFG D2), and so does the K fillet R0.60 (TRIG-MFG §5.1).
   - Concave kinks are blended R1.1 (29.0°, 11.1°, 3.1°): lock §6, deviation ≤ 0.045 mm.
   - A 0.37° fit kink is left as is (6e-6 mm).
6. **Pad cut line drawn straight.** The generator and the table show a 0.022 mm dip there (an R1.1 sliver between two
   collinear pieces), a union artefact.
7. **VarFillet1 recreated** under its own name and place: R1.0 on the R26 lower edge (tip to the groove), 1.0 → 0
   over the R2 tip, tangent propagation off.
   - Its old edge started at z −25.2, inside today's groove.
   - ModifyDefinition would not take a new edge, hence the rebuild of the feature.
   - Alternative: suppress it, which loses the finger-edge rounding.
8. **Dangling references removed.** Sketch5 (M3 joining screws) and Sketch9 (blade thinning) referred to the old R26
   edge (its midpoint, and a point on it). Those relations were replaced by dimensions from the pivot. Nothing moved.
9. **Sketch3 deleted.** It was unused, under-defined and dangling (METHOD rule 5).
10. **Release block material card 1.2842 (90MnCrV8).** SolidWorks has no O1 card; this is the nearest one, in the
    same oil-hardening family. The O1/D2 and 58–62 HRC spec is written in Description (as CAD-D did for 4140).
11. **Recess and dowel hole are separate cut features**, on a reference plane at the recess floor (\|y\| 3.50). They
    are separate machining operations (pocket and Ø1 plunge, TRIG-MFG §5.1). The block hole is a separate cut too
    (wire start hole).
12. **The spot face Cut-Extrude3 on the rear tab is not edited.** It needs a second set-up and leaves sharp notch
    corners, but its function is not established. Listed for CAD-D4 and Gabriel.
