# CAD-A2 handoff: limbs 30 × 5 in the pick's poses

Change log and numbers: `docs/cad/CAD-A2.md`. Snapshot: `data/cad_snapshots/2026-12-03_CAD-A2_limbs.json`. Limb
shape: `docs/cad/CAD-A2/limb_arcs.py` → `limb_arcs.json`. Backup: the pre-CAD-A2 state is
`OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-A_run2.zip` plus CAD-A's recorded edits, or OneDrive version
history. `PX2_backup_2026-12-03_CAD-A2_run2.zip` was rewritten at 16:06 and held the state after round 1 (copy kept as
`PX2_backup_2026-12-03_CAD-A2_run2_round2-start.zip`); it was written again at 16:19 (state after round 2).

## For the next sessions

- **CAD-B** works on these limbs. The retainer crown's width (STR-08 R4 = STR-03 L5, z_B 30–60 / −13.2–16.8) is
  still to do, with the R 40 crown (decision 3). LimbClamp now has the 30 mm slot (D1@Sketch1 30). Its slot width
  D2 (5.0 → 5.10), exit radii and wall stay CAD-B's.
  - The limb centres are now z_B 45.0 / 1.8. The crown apex positions in STR-08's table use the old 42.5 / 4.3.
  - The M5x50 retainer bolt head touches the drawn limb by 1.5 mm³ at z 47.4–52.4 (Load).
- **CAD-A3** draws the strings on these poses: Load axle B(−65.0865, 84.9630), φ 174.60854°; Preload B(−70.5048,
  125.4277), φ 278.74137° (from CAD). The four string parts now show rebuild errors and warnings because their
  in-context sketches still follow the old pose.
- The cam angle is held by angle mates to the limb tip face: Load `Angle1` 41.979387° (flipped), Preload
  `AnglePreloadCam` 130.588214°. A later pose change edits these two values.
  In Preload it also turns MirrorLeftCam-1 inside MirrorA. Cam (decision 9): the right cam is rigid there.

## Decisions

1. **The limb shape is the twin's elastica drawn as 4 tangent arcs per pose**, not one arc.
   - What is dimensioned: radii, arc lengths summing to 182.00 (the strip stays 290 long), and the tip angle; R4 is driven.
   - Fit to the twin: within 0.030 mm (full draw) and 0.023 mm (brace); cam axle within 0.01 mm of the pick (simulated shape, measured CAD).
   - Alternatives: one arc (cannot put the axle and the tip angle both on the pick: the full-draw curvature runs R 327 → 1974); 2 arcs (0.28 mm off); 3 arcs (0.06 mm); a spline (not allowed).
   - Arc4 had to go, because it shared its end point with Line5. Line3 and Line5 were kept, so the faces the cam mates use kept their IDs and no PX2 mate broke.
2. **The section grows symmetrically (D2 20 → 25), and the limbs are moved 2.5 outward by their width mate.**
   - Each limb is placed by a new tangent mate: the inner R2.5 edge on the RiserLeft face. This replaces Coincident29 (Load) and Coincident17 (Preload), whose seam edge does not exist at 30 mm.
   - Result: inner faces kept at 30.0 / 16.8 and centres at 45.0 / 1.8, as STR-03 L1 says.
   - Alternative: an off-centre section in the part. It does not work: Limb-1/-2 map the part's z to world −z and Limb-3/-4 to +z, so one part cannot grow "outward" for all four.
3. **The retainer crown width (STR-03 L5, first half) is left to CAD-B.**
   - STR-08's table row R4 already gives CAD-B that width ("covers the full 30.0 mm limb, STR-03 L5: grow 5.0 mm outward", with R 0.5 edge breaks) on the same Sketch4 / Boss-Extrude1 that CAD-B re-cuts to R 40.
   - Doing it here would mean two sessions editing one feature, with the M5x50 bolt length following each time.
   - The retainers fit as drawn (STR-03, anchor_envelope §4). Only the RearLimbHolder half of L5 is done here (D2 22.5 → 27.5).
   - Alternative: grow the crown now. CAD-B would then redo the same sketch.
4. **The tip-clamp screws stay M4 × 12 (STR-03 L4 not applied).**
   - The screws cross the clamp's thickness: walls 2 + slot 5 + walls 2, along A. Cam y. They do not cross the width. Their stack does not change with a 30 mm limb, and they simply move 5 mm outward with the holes.
   - L4 assumed they grow with the width. The evidence says no.
   - CAD-B's wall 3.0 (STR-08) is what sets M4 × 16.
5. **LimbClamp is lengthened with its one existing dimension, D1 25 → 30.**
   - The clamp shifts 2.5 outward in A. Cam and its inner seat stays put, because the clamp is located by its M3 tab holes, which are tied to the inner seat.
   - Alternative tried and reverted (reloaded from disk): re-anchoring the inner seat on the origin. The sketch's offset-entity chain then would not solve.
6. **The Preload cam angle is now an angle mate**, `AnglePreloadCam`: the cam face to the brace limb's tip face. It replaces `Parallel4` (the cam face parallel to an assembly plane), which can only give φ in 90° steps and cannot reach 278.74°. It is the same construction as Load's `Angle1`.
7. **The fixed second clamp set in MirrorA. Cam is moved by transform**, by the same amounts as its seeds (clamp 2.5, spacer and M4 stacks 5.0). These are unmated pattern copies, so they cannot follow a mate.
9. **The right cam's brace angle is the angle saved in MirrorA. Cam** (rework after audit #1). MirrorA. Cam-3 is rigid in
   PX2 Preload, so the right cam showed the file's old angle (mirrored φ 233.15°, 45.59° off the brace). MirrorLeftCam-1
   was turned in MirrorA. Cam about its axle, 42.921° → 88.509° (= LeftCam-1 in A. Cam). Measured from disk: mirrored φ
   278.74137° (Preload), 174.60854° (Load), axle exact.
   - Tried and reverted: MirrorA. Cam-3 flexible in Preload plus a mirrored angle mate. MirrorLeftCam's axle mate
     (Concentric4 in MirrorA. Cam) is one of Gabriel's broken six, so once flexible the cam left its axle by 25.7 mm.
   - A later Preload cam angle change must turn MirrorLeftCam-1 in MirrorA. Cam too, until Gabriel's MirrorComponent1
     repair restores Concentric4; then Preload can be made flexible like Load.
8. **Left as found:**
   - the string parts' errors (CAD-A3's job);
   - the six broken mates in MirrorA. Cam and the opposite-hand fastener copies. In PX2 Preload, MirrorM3x8 / MirrorM4x12 now show their saved file position, 8 / 16 mm along their axes, after a rebuild. They were already saved there, and Gabriel's own MirrorComponent1 repair re-creates them;
   - the 0.1 mm left/right asymmetry that makes the right limbs overlap their mirrored clamps by about 0.1 mm (CAD-09 §1).
