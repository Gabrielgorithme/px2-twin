# Machining notes: corners whose strength depends on the cutter

One section per part. Each line names a corner that a stress rating counts on, the cutter that must cut it, and the
margin that rides on it. A corner drawn sharp in the CAD gets the cutter's corner radius; when a rating assumed a
radius, that radius is the minimum: never cut the corner smaller. Larger is fine where there is room (ball end mills, no
upper limit; Gabriel 12-21). `FLOOR_FILLETS.md` ranks the corners a larger round would help. Read these before CAM. Geometry read from his CAD, read-only (source
per section).

## PlateSliderV3_M (right carriage plate) and PlateSliderV3 (left), 7075-T6

Source: PLATE-R075-CHECK, 2026-12-21. Both SLDPRT read in SolidWorks, opened read-only, closed unsaved, SHA-256
identical before and after (`docs/mfg/PLATE-R075-CHECK_corners.json`: edge coordinates, volumes, hashes).

**Both plates, since 12-29 (CARRIAGE-TAPE-CAD): the lane is 2.25 thick, was 1.90.** The 0.35 is on the inner face only: that face is cut 0.35 less deep, same
set-ups, same 6.10 stock. The head now stands 3.85 above the lane face, was 4.20.

**Both plates, tooth's outer face 4.20 deep from the plate's outer face, was 4.10 (CARRIAGE-TOOTH-CAD 12-29).** Same set-up, same cutter for its R1.0 foot round.
The string's R1.5 round does not move: it now runs out on the face at a shallow edge (21 degrees), broken 0.3. The string leaves the round there: no burr, polish it.

**Right plate, PlateSliderV3_M: both floor rounds are in the CAD. Cut them as drawn.** The round is 1.0 since 12-29, was 1.2: with the thicker lane a 1.2 round
leaves too little room to the inner plate when folded. The inner plates carry no sheet any more, so there is no relief to cut with it.

| Corner (right plate) | CAD radius | Cutter | Rating (cocking, E37, fatigue 338 MPa, simulated) |
|---|---|---|---|
| Lane face to head wall, the three edges from the string window to the R3 end | **1.0** | ball end mill of R1.0 or less, e.g. a D2 ball (R1); neck at least 3.9 mm free. Rough with the r 0.75 corner-radius mill | 264 MPa, **u 0.78** (lane 2.25; was 286, 0.846) |
| Floor of the D4.8 x 2.6 mm screw recess | **0.30** | D4 end mill, R0.2 corner (Gabriel 12-30) | 254 MPa, **u 0.75** (lane 2.25; was 283, 0.836) |

- The part needs the 0.30 round as drawn: left at 0.2 it read u 0.96 to 0.98 on the plate before 12-29 (simulated; not solved on today's thicker lane).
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

## IgliCoating (since 12-29: PTFE glass-cloth tape 0.30, on the two outer plates only)

- Nothing to mill: tape with glue on one side, stuck on and cut by hand with a blade. Steps: bench sheet section 9, "Carriage tape and spacer".
- Drawn 0.30 (tape 0.25, 0.295 with its glue), slots 0.5 wider all round than the plate's. The four 0.5 mm iglidur W300 sheets are gone; the inner plates stay bare.

## SliderSpacer (between the two carriage plates)

- Drawn 8.00 wide, was 7.80. **Cut it last**, to the measured body with its tape on, for 0.20 of side play in total (same bench step). Outline and hole as before.

## PlateSliderV3 (left plate): lane corner

**Left plate only since 12-22. Head side, lane face around the head: use the r 0.75 corner-radius end mill.** This is the floor where the 2.25 mm
lane meets the 3.85 mm tall head (1.90 and 4.20 before 12-29) (the "string-window corner" / "head pocket floor" of PLATE-FIX and MARGIN-SWEEP).
It is sharp in the CAD (one edge chain, no fillet). The cutter's corner radius becomes the round, so:

| Corner (left plate) | CAD radius | Length mm | Cutter | Rating that depends on it |
|---|---|---|---|---|
| Lane face to head wall, straight edge at the window (the stress peak sits here, 0.1-0.4 mm from the window wall) | 0 (sharp) | 0.69 | r 0.75 corner-radius end mill | see below |
| Lane face to head wall, second straight edge (14.9 deg kink) | 0 (sharp) | 2.88 | r 0.75 corner-radius end mill | see below |
| Lane face to the head's R3 end, to where it meets the outline | 0 (sharp) | 3.93 | r 0.75 corner-radius end mill | see below |

- Cutter: his r 0.75 corner-radius end mill, cutting length at least 3.9 mm (the head is 3.85 mm tall above the lane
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

- Left plate (PlateSliderV3): same chain, same cutter. Solved 12-29 with the 2.25 lane: **u 0.62** with r 0.75 (210 MPa, simulated,
  two densities within 0.4 %; 0.687 with the 1.90 lane), so r 0.75 is enough there. It replaces the 0.62 estimate.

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

**Top edge under the cable bar (redrawn 2027-01-02, PLATE-BAR-FIT).** Both large middle plates, part of the outline, same set-up, no new tool: flat, round R3.8, straight ramp, round R4.2, flat.
- The inside round is R3.8: a 4 mm end mill follows it with room to spare.
- It clears the bar by 0.30 as drawn. **Don't leave metal there:** 0.1 too high still goes together, 0.3 touches. On the bench a 0.20 feeler goes in all along, both sides.
- Plates cut from older files hit the bar by 0.5: don't use them.

## Limb tip clamps (four: two left, two right), 7075-T6 (in the CAD since 2026-12-28)

**Measure the real limbs first, all four, thickness and width near the tip, then cut the pockets.** Pocket = thickness + 0.05 to 0.10, width + 0.10. Drawn 5.10 x 30.10 for a limb of 5.00 x 30.0. The old plastic spacer forgave a limb that was not 30.0 wide; the closed pocket doesn't. A limb that ends up loose: a 0.05 metal shim on the flat wall away from the axle.

**Two set-ups on the mill, then the drill press.**
1. *Pocket side:* pocket 17 deep, 4 mm end mill, ends full rounds R2.55; pocket mouth R1.5 all round; outline with its corners R4.55 and the 0.5 x 45 edges.
   **Open the two ends of the pocket towards the mouth,** same cutter, same set-up, width stays 5.10. Steps of 0.5 mm in depth are fine.

   | Depth below the mouth | 9 | 7 | 5 | 3 | 1.5 |
   |---|---|---|---|---|---|
   | Pocket length | 30.10 | 30.11 | 30.16 | 30.23 | 30.30 |

   0.10 more at each end is the aim, 0.05 to 0.15 is good, 0.03 is too little. (If your pocket is not 30.10, add the same differences.)
2. *Cam side:* the nose, the axle's hole and its edge in one go. Hole **6.05 x 8.5 deep, flat floor, milled round with a 4 mm end mill** in small steps to a hand fit on the finished axle. Not reamed: a reamer can't reach the floor. Never wider than 6.05: at 6.10 the axle leans twice as much. **Edge of the hole R1.0**: it carries the axle in a shot without a bolt. Not smaller: at R0.6 the wall already reaches its limit for 25 000 shots (simulated).
   The small hole of 2.0 in the floor, off centre, is there to push a stuck axle out: drill it through.
3. *Drill press:* the cross pin's hole through both walls in one pass, 2.9, then ream 3.0.
- The edges on the back of the nose are broken by hand.
- Write down the measured depth of each axle hole and mark the clamp: the axle is cut to it.

**Limb's cross pin hole** (replaces the old way with the spacer and two tightened screws): push the limb to the bottom of the finished pocket and hold it there with a clamp. Drill 3.0 through the clamp's reamed holes, low feed, wood behind. Take the limb out, open its hole to 3.2, seal the edge with a thin coat of epoxy. The hole is 7.0 from the limb's end. Glass dust: mask, and wet or with a vacuum.
- Corner at the bottom of the axle's hole: R0.5, a 4 mm cutter with a 0.5 corner. The axle's R1 end clears it.
- **Look at the limb's edges too:** both ends of the pocket are full rounds now, drawn for limb edges of R2.5. A limb with square edges doesn't go in.

## Lever arms, mid arms and trigger halves (BODY-PINS, TRIGGER-TOUCH; in the CAD since 2026-12-28)

- **Hinge hole of each cocking arm: blind, from the inner face,** 3.3 deep, 1.0 mm of metal left outside. Its inner edge 0.3 round (countersink lightly, then a stone). The hub round the hole is R5.7.
- Outer body plates: the lever pivot hole's outer edge 0.3 round, same tool.
- Mid arms: the R1.0 round at the bottom of the scallop with a 2 mm ball, or a cutter of 3 mm or less with a R1 corner; it runs out with the cutter. No new set-up.
- Trigger halves: the front edge's R1.0 and the 0.5 back chamfer follow the new line. The lower M3 x 4 sits 0.25 further back than before.
- **Never mix old and new:** a trigger half or a mid arm cut to the old shape touches the other part at the rear stop.

## Lever magnets: block magnet slot in SliderBody_MidPlateV2 and its mirror, magnet pocket in ArmSpacer (hand bar)

Source: MAGNET-DISC, in the CAD since 2026-12-28 (BOW-EDITS-CAD). It replaces the steel strip.

- Slot for the bought block (10 x 3 x 2) in each inner plate: 4.8 long x 2.2 high x 1.7 deep, 2 mm cutter, a separate cut in the same set-up as the guide's pockets.
- **Try the bought block in both slots before the plate leaves the set-up.** It has only about 0.04 mm of play. Tight: open the slot about 0.05. Never press the block, it chips.
- Hand bar: drill the screw holes first, mill the magnet's pocket last.
- **The block goes in before the inner plates close, with the bolt guide. Afterwards it can't, and it can't come out.** A spot of epoxy stops the rattle.
- Fit the magnets after all filing. Stack all three as they snap together, pen dot on each upper face, fit every one with its dot up.
- Glue the upper 6 x 2 under the block with epoxy: 1 mm past the block's rear edge, 2 mm past its front edge, middle of the gap. Glue the other in the hand bar. No pressing, they chip.
- Check with calipers: upper magnet at least 0.3 inside the plates' lower edge, lower one at least 0.15 below the bar's top.

## Riser and rear limb holders: the 10 mm pin hole is one hole through both parts

Source: `docs/handoffs/HOLDER-PINHOLE.md`; shopping list rows P43 and K22, and its "Assembly notes" (tightening).

- **Never finish this hole in the riser alone, or in the holder alone.** Screw the holder on in its place first, both M4 x 10 low heads (DIN 7984) at 2.4 N·m, dry. Then open the hole to **9.8 through both parts together** and ream it **10H7**, in one go.
- At final assembly loosen the screws and tighten them again, with blue threadlocker.
- Pin: hardened 10 x 16 cut to 12.5, the maker's end in the riser, the cut end outside, flush with the holder.
- Riser and left holder, riser and right holder stay pairs from then on: mark them.
- The riser's holes for the limb posts' pins are another job: milled under size, then reamed 5H7, both in one set-up. See "Limb posts" below.

## Sunk screw heads (SCREW-HEADS-CAD, in the CAD since 2027-01-01)

Simulated geometry, mm, read from his CAD. Screw heads by catalogue (`assumed`): measure the bought ones first.

- **Front limb holder, 7 thick:** two holes 3.2, two stud holes 3.1, all four countersunk 90 degrees to **Ø6.4** at the outer face.
- **Riser, four front edge holes:** drill 2.5, 6.0 deep, tap M3. The screw goes 4.5 in.
- **Rear limb holder, 11.35 thick, out of 12 plate:** recesses Ø7.7, 2.8 deep, for heads 7.0 x 2.8. Deepen a recess, not the plate, if a bought head is taller.
- **Left outer body plate, upper front: countersink Ø6.2 is the maximum.** 0.60 of metal is left at the edge and a deeper cut thins it quickly. Stop when the head is level; a head of 6.0 x 1.7 stands 0.1 out at Ø6.2: file the head.
- **Right outer body plate, same hole:** 2.5, tapped M3, no countersink.

## Folding handle: grip halves and bow piece (HANDLE-REAR-CAD, in the CAD since 2027-01-01)

Simulated geometry, mm, read from his CAD. Cutter sizes are the drawing's, not tried.

**Grip halves, `HandleBoneLeft` and `HandleBoneRight`**
- **Print and try the soft strip (P70) before you cut them, if you can.** Its walls are 0.3 to 0.5 thick and nobody has printed one. If it fails, only the strip's pockets change.
- Eight small pockets for the strip's pegs, four per half (the foremost one, x -286.0, gets no peg and can be left out): round 2.1, neck 1.7 wide, middle 1.4 under the top edge. **2 mm flat cutter.** The two rear ones of each half are cut from inside, half-width 7.6 to 8.6; the two front ones from outside, 7.6 to 9.2, hidden by the wood. The neck is narrower than the cutter: cut the round first, then open the neck with a smaller cutter or a file.
- **Key's first slot: each long side in one pass, in the same set-up, from the lip through the new metal. No proud step above the lip.** A step of 0.03 there read 2970 MPa (simulated, a trial shape). The saved CAD has one flat face per side. No relief is drawn.
- The two holes for the front pegs, 2.0, are **not milled**: drilled by hand at assembly (bench sheet, section 10), after the strip has been tried.

**Bow piece, `HandleBowPiece`**
- Low corner between the rounded ends and the ears: **R2, with a 3 mm ball end mill,** not a 4 mm one (a cutter the size of the round chatters in the corner). From the side it has to reach 14.3 down past the plate's end: check the free length.
- The slot's low inside edges stay square. Nothing is filed there.
- Underside of the two rounded ends: now the handle's clean skin (next block). Same clampings as before.

**The clean skin: upper woods, metal strip of `HandleLeft` and `HandleRight`, bow piece's ends** (HANDLE-SKIN-CAD, in the CAD since 2027-01-01)
- One surface runs over all three. **Same set-ups as before.** Ball end mill: the tightest hollow is R24, so any ball he has fits; the larger, the smoother. Small steps, finish by hand along the handle.
- **Leave 0.5 on the wood, glue it in, then take wood and metal down together**, by hand or in one pass: the seam comes out flush.
- Hidden round on the metal step under the wood, **R2.7, from the rear end 15 long**: 3 mm ball, or a 5 mm ball (R2.5) if it reaches. The wood has the matching R2.7 in its step, 1 mm shorter. If the wood does not sit down, ease the wood there, not the metal: the wood over it is 1.4 at its thinnest.
- The bow piece's ends are milled by themselves, 0.12 from the wood: don't sand across that gap.

## The cable bar (Tensioner), new shape of 2 January 2027
Read from the CAD, no toolpath made. Wait for the go in `docs/mfg/CUT_GATE.md`.

**Plate:** 7075-T6, **16 mm or more**, about 85 x 115 (part 71 x 99, rest is frame; `assumed` margin). The part is 14.99 tall, so 15 leaves nothing to skim. 16 leaves 0.5 a side, 20 is easier to hold.

**Holding (`assumed`, a proposal):** leave a frame of plate round the part with four tabs about 2 thick: two on the mount's straight sides, one outside each tip. Two dowel holes in the frame, drilled in set-up 1, give the place back after the flip. Cut the tabs last, file them flush. The frame stays flat in the vise or on the table, the sculpted faces never get clamped.

| Set-up | What | Cutter |
|---|---|---|
| 1, from above | flat top of the mount (the bolt holder sits on it), rough the arms, half of the outline | 4 mm end mill |
| | window behind the bridge, 5.1 wide | 4 mm end mill |
| | sculpted top of the arms, fine steps | 3 mm ball |
| | knob holes: Ø6.4 through, Ø13 flat floor at **9.6 under the mount's top**, which is 5.6 under the arm's top face at the knob (that face is 4.0 under the mount's top). The knob's spigot is 5.4 long: shallower than 5.4 and it bottoms. Floor corner R0.5, not larger | 4 mm end mill, R0.5 corner |
| | flare at the top of each knob hole: R6 over the top 2.5 (from 4.0 to 6.5 under the mount's top), by small height steps. **Smooth, no step left: this edge carries the most** | 3 mm ball |
| | edge break of the mount, 1.0 x 45 | 45 degree mill |
| | two M4 holes: drill 3.3, two M3 holes: drill 2.5 | drills |
| 2, from below | underside of the mount, rounds R3.5, hollow R12 behind the corner | 3 mm ball |
| | sculpted underside, rest of the outline | 4 mm end mill, then 3 mm ball |
| | 90 degree seats for the M6 screws: Ø7.2 at 10.8 under the mount's top, opening to Ø13.6 at 14.0. Above them a short taper, Ø7.2 to Ø6.4 at 9.8 | 45 degree mill; taper with the 3 mm ball |
| | low edges | 45 degree mill, or 3 mm ball |
| Drill press | Ø4.1 cross hole through the mount's side, 24.3 from the rear end, 5.33 under the top | drill |

Everything can be reached from above or below, nothing is hidden (computed on the shape). Thinnest place of the arms 2.25; that leaves out the 9 mm round each knob's axis, where the metal between floor and screw seat thins to 0.2 at the edge of the Ø6.4 hole. The hollows were rounded with a ball of 2 to 3 mm radius, so the 3 mm ball (R1.5) fits. The corner at the mount is R8, seen from above.

## Where the other bow parts have their note

Nothing new here, only the place to look.

| Part | Where |
|---|---|
| Tensioner | the section above, "The cable bar" |
| Cams | Groove cutter and grooves: `docs/cad/CAM-FLOW-CAD/CHANGE_LOG.md`. Rounds and pocket: `docs/cad/CAM-DRYPROOF-CAD/CHANGE_LOG.md`, "Machining". The dot that shows which side is up: `docs/trigger_hw/bench_sheet.md` part 8, step 1. Read the cam line in `docs/mfg/CUT_GATE.md` before you cut |
| Limb posts | `docs/trigger_hw/bench_sheet.md` part 8, step 7: trial hole first, 5.03, one set-up |
| Front limb holders | `docs/trigger_hw/bench_sheet.md` part 8, step 4: press test of one cushion before you cut |
| Rear limb holders | the section above, and `docs/trigger_hw/bench_sheet.md` part 8, step 4 |
| Cable knobs | Which size to cut: `docs/strings/BUILD_STRINGS.md` part 4, from your two finished cables. Fitting: `docs/trigger_hw/bench_sheet.md` part 8, steps 5 and 6 |
