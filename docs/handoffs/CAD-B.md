# CAD-B handoff: limb root crown and tip clamp in SolidWorks

Change log and every number: `docs/cad/CAD-B.md`. Snapshot: `data/cad_snapshots/2026-12-03_CAD-B_limb_root_tip.json`.
Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-B_run2.zip`. Values are `from CAD`
(nominal) unless marked.

## What is in the CAD now

- **Root (STR-08 §2):** retainer crown R 40, apex unchanged (0.35 overlap kept), R 1.0 blends; front blend tangent
  6.69° / s ≈ 20.00 (check (a) ≥ 5.0° / s ≥ 18.83: pass, 2.0 mm past the rear-stop contact end at s 17.99, which is
  `simulated`); sagitta at apex ± 4.0 = 0.2005 (check (b)); crown 30.1 long, covering the limb's full width z_B 30–60 /
  −13.2–16.8, R 0.5 break on its outer end. M3x8 (CAD-13) untouched. M5x50 kept: it follows the counterbore and
  still engages 17.6 mm of thread.
- **Tip (STR-08 §3, AS-SIZE §3.4):** LimbClamp 7075-T6, slot 5.10, spacer 5.10, blind slot with a 3.0 end wall
  (floor at a −3.0), R 1.5 exit edges, tension-side wall 3.0, compression wall 2.0. Limb tip straight 47.0. Wall
  screws M4x18. The clamp's place on the limb, the cam axles and φ did not move (the cams shifted 0.04–0.05 mm
  along their own axles).

## For the next sessions

- **Shop notes for the drawing pack (CAD-Z):** slot width = measured strip thickness + 0.05…0.10 (5.10 +0/−0.05 for a
  5.00 strip); spacer ground to the measured slot width; floor flat and square within 0.05; limb end face square
  ±0.5° with its edges broken 0.5 × 45° (the swept limb has no separate end feature to carry that break); no tape or
  film on the slot faces; crown checked against an R 40 template.
- **Two clamp hands.** The upper clamps (LimbClamp Default, MirrorLimbClamp) have the stop at part x 0…3. The lower
  clamps are their mirror images: A. Cam's LimbClamp-2 uses configuration **Lower**, and the lower right uses
  `SDSliderTest\MirrorLimbClamp1.SLDPRT` (Lower), a file SolidWorks wrote for PX2's MirrorComponent1. In the shop that
  is two parts and their two mirror images.
- **Gabriel's MirrorComponent1 repair (DESIGN_LOCK §6)** now also covers the right-side wall screws: they are still
  `MirrorM4x12` copies (12 long) and should become plain M4x18. After the regeneration, MirrorA. Cam has two
  over-defined warnings (Coincident20, Distance4) in place of its six broken mates.
- The crown's Ø8.85 M5 counterbore leaves **0.425 mm** of aluminium behind the crown apex. With the longer post this
  thin wall sits at z_B 55–60, under the limb's flat (it was at 47.4–52.4 before, also under the limb).

## Decisions

1. **Crown length 22.5 → 30.1, not the +5.0 that STR-03 L5 quotes.** +5.0 ends the crown at z_B 57.4. That is inside
   the limb's 25 mm flat (to 57.5), so its R 0.5 edge would bear on the flat, which STR-08 R4 forbids ("covers the full
   30.0 mm limb… both edges beyond the 25 mm flat"). 30.1 puts the outer end at z_B 60.0 = the limb's outer face.
   Alternative: +5.6 (the edge just past the flat). Rejected: R4 asks for the full limb, and nothing sits beyond
   (anchor_envelope §4).
2. **Only the tension-side wall goes to 3.0. The compression wall stays 2.0** (AS-SIZE §3.4 sizes only the tension-side
   wall). Alternative: both walls 3.0 through the shared offset. Rejected: the closed-end outer arc would grow
   1.05 mm toward the cam, which has a 0.4 mm gap, and the tab carrying the axle half-bore would move, which shifts
   the clamp on the axle. The shared offset was split into two wall dimensions. Three construction entities that tied
   the walls together (Arc5, Arc8, Line17) were deleted, and D6 was set to 1.95 so the tab stays put.
3. **The blind slot is a 3.0 boss (EndWall) on the slot's own stadium**, linked to Sketch1 by equations. Alternative:
   rebuild the clamp as a block with a 17-deep pocket. Rejected: it renumbers the faces used by A. Cam's and PX2's
   mates and by every fillet and chamfer. One extrusion cannot carry two depths, so a second feature is unavoidable.
   The stadium profile gives the limb's end its full section to bear on, adds no internal corner for the Ø4 cutter,
   and leaves the spacer untouched.
4. **Axle half-bore depth 10 → 8.** At 10 it cut a 0.83 mm groove into the thicker wall at w −9…−7, over the limb
   (wall 2.18 there). The 6X25 ends at w −9.1, so the bore now ends at the tab's end face, 0.1 mm past the pin.
   Alternative: keep 10 and accept the notch. Rejected: it sits near the held edge, where AS-SIZE's plate bending peaks.
5. **Spacer seat Ø 5.0 → 5.10 together with its thickness.** A 5.10 spacer with a Ø5.0 seat cannot be drawn: the
   seat no longer meets the sides. 5.10 matches the slot end's R 2.55.
6. **A "Lower" configuration of LimbClamp for the lower limbs.** The lower clamps are A. Cam MirrorComponent1
   copies turned 180° about the thickness axis. They were valid only while the clamp was symmetric along the limb.
   With the end wall at one end they put the stop at the exit (438 mm³ into the limb). The physically right fix is an
   opposite-hand part, but the API cannot edit MirrorComponent1's handedness (UI only). Lower is exactly that
   opposite hand (the base is symmetric along a), it keeps every mate, and SolidWorks then generated the matching
   right-hand mirror part itself.
7. **M4x18, not M4x16.** No M4x16 file exists; STR-03 L4 allows 16 or 18, and the stack (10.1 + washer + nut) needs
   about 15. Alternative: create an M4x16 part. Rejected: a new fastener file for no functional gain.
8. **PX2 Preload Coincident18 rebuilt as Load's construction** (the limb's end face on the slot floor). Its old
   entity was an edge of a different limb (Limb Preload-3) and only held by coincidence. Re-pointed as it was, it moved
   the cam 14 mm.
9. **MirrorA. Cam kept as PX2's MirrorComponent1 regenerated it.** PX2's mirror feature rewrites it on every rebuild
   that follows an A. Cam change. It holds the right cam at exactly the same pose (φ 174.60854° / 278.74137°).
   Before this task it had six broken mates; it now has two over-defined warnings.
