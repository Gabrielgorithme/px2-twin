# Machining notes: corners whose strength depends on the cutter

One section per part. Each line names a corner that a stress rating counts on, the cutter that must cut it, and the
margin that rides on it. A corner drawn sharp in the CAD gets the cutter's corner radius; when a rating assumed a
radius, that radius is the minimum: never cut the corner smaller. Larger is fine where there is room (ball end mills, no
upper limit; Gabriel 12-21). `FLOOR_FILLETS.md` ranks the corners a larger round would help. Read these before CAM. Geometry read from his CAD, read-only (source
per section).

## PlateSliderV3_M (right carriage plate) and PlateSliderV3 (left), 7075-T6

Source: PLATE-R075-CHECK, 2026-12-21. Both SLDPRT read in SolidWorks, opened read-only, closed unsaved, SHA-256
identical before and after (`docs/mfg/PLATE-R075-CHECK_corners.json`: edge coordinates, volumes, hashes).

**Right plate, PlateSliderV3_M: both floor rounds are in the CAD since 12-22 (PLATE-ROUNDS-CAD). Cut them as drawn.** Both corners
sit just under the 0.85 target, so there is nothing to give away. Cut this plate and the liner relief (IgliCoating, below) as a pair:
the 1.2 mm round overlaps an uncut inner right liner by 0.28 mm when folded.

| Corner (right plate) | CAD radius | Cutter | Rating (cocking, E37, fatigue 338 MPa, simulated) |
|---|---|---|---|
| Lane face to head wall, the three edges from the string window to the R3 end | **1.2** | ball end mill of R1.2 or less, e.g. a D2 ball (R1) stepped over the round; neck at least 4.2 mm free. Rough with the r 0.75 corner-radius mill | 286 MPa, **u 0.846** |
| Floor of the D4.8 x 2.6 mm screw recess | **0.30** | **D0.6 ball end mill (R0.3), 2 flutes, long neck at least 3 mm free**, one lap at recess radius 2.10 | 283 MPa, **u 0.836** (0.846 on the study shape; mesh scatter about 1 %) |

- The small ball mill is a stock size (listed R0.3, D4 shank, long neck). Gabriel's smallest corner radius on a flat mill is 0.75, too big for
  this recess: it would leave a D3.3 flat under a D4.5 head. Rough the recess with a flat D2 mill to 0.3 mm above the floor in the outer
  0.4 mm, so the ball mill takes a light cut. A smaller radius here is not allowed: 0.2 mm reads u 0.96 to 0.98.
- **Do not widen the recess.** D5.0 with a 0.35 mm round reads u 0.92, because it thins the 0.40 mm wall to the string window (one mesh).
- **Screw M2.5x16 ISO 4762 12.9: select it, or break its edge. The flat ring under the head must be D4.1 to D4.2.** The recess flat is D4.2; a wider
  ring rides on the round, at the plate's u 0.836 corner. The standard gives D4.18 as a *minimum* for this ring, with no useful maximum (the head goes up
  to D4.5), so a good screw can still be too wide.
  1. Measure the flat ring under the head (calipers or a magnified photo), not the head's outside. D4.1 to D4.2: use it as it is.
  2. Wider: break the under-edge at 45 deg until the ring is D4.2. On a full D4.5 head that is **0.15 mm**; 0.05 mm is not enough. Below D4.1: take
     another screw (at D4.1 the pressure under the head is already about 272 MPa against the 250 guideline; yield 460).
  3. Centre the head in the recess while tightening (same gap all round, 0.15 mm for a D4.5 head: a strip of shim or paper helps). The D2.7 hole lets
     it sit 0.1 mm off, and then even a D4.2 ring climbs the round by 0.017 mm on one side.
  4. Check with marker ink on the recess floor and its round: tighten lightly, remove. The ink must be rubbed on the flat only. Any rub on the round:
     re-centre or break the edge a little more. Looking for light under the head does not work, the gap is too small to see.
  Torque stays 0.57 N.m, oiled.

## IgliCoating (plastic liner, W300 0.5 mm)

- New 2.2 mm wide slot at the lower-front edge of the middle pocket, 1.55 mm between centres, same D2 mill as the pocket's R1.1. It is needed
  on the inner right liner. All four liners share the file, so all four get it: one part number, 1.9 mm2 less plastic each.

## PlateSliderV3 (left plate): lane corner

**Left plate only since 12-22. Head side, lane face around the head: use the r 0.75 corner-radius end mill.** This is the floor where the 1.9 mm
lane meets the 4.2 mm tall head (the "string-window corner" / "head pocket floor" of PLATE-FIX and MARGIN-SWEEP).
It is sharp in the CAD (one edge chain, no fillet). The cutter's corner radius becomes the round, so:

| Corner (left plate) | CAD radius | Length mm | Cutter | Rating that depends on it |
|---|---|---|---|---|
| Lane face to head wall, straight edge at the window (the stress peak sits here, 0.1-0.4 mm from the window wall) | 0 (sharp) | 0.69 | r 0.75 corner-radius end mill | see below |
| Lane face to head wall, second straight edge (14.9 deg kink) | 0 (sharp) | 2.88 | r 0.75 corner-radius end mill | see below |
| Lane face to the head's R3 end, to where it meets the outline | 0 (sharp) | 3.93 | r 0.75 corner-radius end mill | see below |

- Cutter: his r 0.75 corner-radius end mill, cutting length at least 4.2 mm (the head is 4.2 mm tall above the lane
  face; check the tool's flute length before CAM). Floor and walls in the same pass, so the round is continuous along
  the 7.5 mm chain. The lane face is open to the outline, so the tool reaches the whole chain from outside; at the
  R3 end the round simply runs out through the plate outline.
- Do not finish this floor with the r 0.5 or r 0.2 mill, or a flat end mill. Not even a rest-machining pass.
- Margin it carried on the right plate before 12-22 (it governed; cocking to the rear stop, every stroke, so fatigue at 25 000 cycles
  against 338 MPa, ledger #24; simulated, PLATE-FIX FE, converged):

| Cutter at this corner | Peak von Mises as PLATE-FIX rates it, E37 (E40 x 37/40) | Fatigue u (target 0.85, fail 1.0) | Yield u (460 MPa) |
|---|---|---|---|
| r 0.75 (required) | 321.6 MPa | **0.951** | 0.699 |
| r 0.5 | 367.6 MPa | 1.09, **fails** | 0.799 |
| r 0.2 / flat | higher than r 0.5 (not solved) | fails | n/a |

- Left plate (PlateSliderV3): same chain, same cutter. Solved 12-21: **u 0.687** with r 0.75 (232 MPa, simulated,
  converged), so r 0.75 is enough there. It replaces the 0.62 estimate.

Not covered by this note (no rating depends on their cutter today): the small tooth-step face on the head, the window
slot's R1.8 end and the outline's internal vertical rounds. Normal practice applies (internal vertical corners at or above
the CAD radius, lock 6 "Machinable internal corners").

## Sear, 7075-T6: the 28 steps between centre and cheeks

Drawn R0.75 in the CAD (SEAR-EDGE, 12-21). Cut them with the r 0.75 corner-radius end mill or a ball end mill of R0.75 or less,
stepped over the round. Never sharp: the sharp steps had no finite stress. Highest step u 0.498 (600 N latched, simulated, converged).

## SliderBody_MidPlateV2, its mirror and BoltGuide: lugs in closed pockets (these parts have no drawing sheet; this is their note)

Source: PLATE-CAD and GUIDE-LUG, 2026-12-26 (CAD read back; stresses simulated on assumed dry-fire inputs, 9 in 10).

**Play of the guide's lugs in the plates' pockets, up and down: 0.05 mm as drawn, 0.1 mm at most. Check it with feeler gauges.**

| Pocket height against lug height | CAD |
|---|---|
| Rear pocket / rear lug | 2.15 / 2.1 |
| Front pocket / front lug | 1.75 / 1.7 |

- Why: with more play the plate's rear pocket is hit harder, u 0.62 at 0.05 mm, 0.75 at 0.10, 0.85 at 0.15 (limit 460 MPa).
- **Cut the pockets first, then the guide's lug tops to fit them:** take the lug tops down in small steps until the lug slides in by hand with a
  0.05 feeler beside it and a 0.10 one does not go. If a 0.10 goes in, make the guide again, not the plates.
- Plates, from the inner face: 1.2 mm end mill for the pockets (corners R0.6, 1.1 deep). Break the pockets' edges by 0.2.
- Guide, from the top: **the front lug runs into the bar's side with R4.0 at all four ends** (R2.0 before 12-26). An end mill of D8 or less, following
  the outline. Never smaller or square there: the bar bends most at that spot. The rear lug keeps its R1.0 at the front and its R0.6 reliefs at the rear.
- Guide's top, where the flat rear strip runs into the 20 degree slope: **one long R20 round** (R2.0 before 12-27), 7 mm long. Contour it with the slope, same ball end mill,
  same set-up. No step or tight corner there: with R2.0 it was over the strength target in a dry fire (u 0.90).

## Lever magnets: strip pocket in SliderBody_MidPlateV2 and its mirror, magnet pocket in ArmSpacer (hand bar)

Source: LEVER-MAGNET, in the CAD since 2026-12-28 (SMALL-EDITS-CAD).

- Strip's pocket in each inner plate: 2 mm cutter, same set-up and depth as the guide's pockets.
- Hand bar: drill the screw holes first, mill the magnet's pocket last.
- **The strip goes in before the inner plates close, with the bolt guide. Afterwards it can't.** A dab of epoxy stops the rattle.
- Strip: plain steel 2 mm, 9 x 4.8. File its four long edges 1.2 (on the wide face) by 0.8 until it drops into the pockets by hand.
- Fit the magnets after all filing. Let them snap together, mark the two faces that touch, and glue them so those faces look at each other.
  Epoxy, no pressing (they chip).
- Check with calipers: upper magnet at least 0.3 inside the plates' lower edge, lower one at least 0.15 below the bar's top.
