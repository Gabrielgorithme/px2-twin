# CAD-GAB2 handoff: Gabriel's 12-04 review fixes, session 1 (2026-12-05)

Change log with every number: `docs/cad/CAD-GAB2.md`. Snapshot: `data/cad_snapshots/2026-12-05_CAD-GAB2_review_fixes.json`.
Backup: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-GAB2_run2_round2.zip`. All values are `from CAD` unless labelled.

**Done:** 9 (black PLA spacer), 11 (W300, already set), 7 (FrontSpacer flush), 5 (sear nose dowel), 3 (answered), part of
2 (sliders turned back, travel limit fixed), plus the Preload `Concentric5` repair.
**Moved out (coordinator 12-05 01:10, option (a)):** 1, 10, 6 (M4x14 made, not placed) and the cam part of 8 are now
CAD-GAB2B; 4, the string part of 8 and the PlateSliderV3 / MidPlate2 rub found at the rear stop are CAD-GAB2C
(`run2/specs/CAD-GAB2BC.md`). This task's scope is what it did; nothing was started on the moved items.
Post-session backup (orchestrator, 01:03): `OneDrive\PX2\_backups\PX2_backup_2026-12-05_CAD-GAB2_run2.zip`.

## Answers for Gabriel

**Why the top rear pin is in two pieces (item 3).** It is the closer rod: two 3x7.5 dowels, each pressed in its carriage
plate and carrying the trimmed iglidur bushing that closes the nut. It is split on purpose. A single rod across the
middle would cross the nut while the nut is still open (40–60°) in the last 4.5 mm before the rear stop (swept in the
CAD: nothing else is ever in that gap). The two bushings push the nut shut from each side; the middle stays free for it.

**Limb clamp screws M4x14 (item 6).** Stack 3.0 + 5.10 + 2.0 = 10.1, plus one washer under the nut. With the CAD's washer
(0.75) and nut (3.01) the screw tip ends 0.14 mm past the nut. With ISO parts (washer 0.8, nut 2.9–3.2) it ends between
0.1 mm short of and 0.2 mm past the nut face. So the thread engages the full nut height, within one thread, with no
spare length. Today the left side has M4x18 (about 4 mm sticking out) and the right side M4x12 (1.1 mm of thread in the nut,
not enough). The part `Fasteners\M4\M4x14.SLDPRT` is made. The swap is not done yet, because it regenerates the
mirrored cam assembly (see the split).
Note on the PLA spacer: the two M4 screws of a clamp squeeze the spacer (about 123 mm² net, `from CAD` volume ÷ 5.10).
At an assumed 2 kN per screw (moderate torque) that is about 33 MPa, about half of PLA's compressive yield (60–70 MPa,
`assumed`). PLA creeps under that, so tighten them snug rather than to full M4 torque.

**Rear stop (item 2).** The design's stop is the two middle iglidur sliders on the rear pin touching the end of the
middle plates' slots, with the pin at B −183.52 (the twin's rear stop). That "cushion" is intended (DESIGN_LOCK §4,
CAD-C), so iglidur touching the slot end there is not a conflict. What Gabriel saw had two CAD causes, both fixed:
- the four rear sliders had flipped end for end, so their long end hit the slot end 2 mm early;
- the travel limit could be dragged past the stop.

Clearances at the stop now: middle sliders touch the slot end (the stop), outer sliders 0.30 mm from theirs, slider
flange 1.89 mm from the latched nut, rear pin 2.55 mm from it.
**New problem found:** the carriage side plates (PlateSliderV3 and its mirror) hit MidPlate2, the block that carries the
nut pivot, 0.47 mm before the sliders reach the stop (2.7 mm³ of overlap per side at the stop). This is aluminium on
aluminium, and it is not caused by Gabriel's new fillets. It needs a small relief, but that relief sits next to the
frozen nut's pivot support, so it goes to the next session with the numbers (section "Proposed split").

**IgliCoating against SLIDE-CHK.** SLIDE-CHK reads the sliders (flats 3.0, bores, across flats 6.1 / 4.1) and the slot
widths 6.2 / 4.2. None of those changed. In the coating itself the straight slot flanks and the R2.1 / R3.1 / R6.0 /
R19.166 faces are unchanged. Gabriel's edit:
- shortened the inner R14.9 flank of the front pin's curved slot from 22.12 to 17.93 mm of arc, ending in an R0.5 corner;
- rounded the outer corners (R0.5–R1.1);
- cut the front end 1.8 mm shorter and split a small front piece off as a second body.

No SLIDE-CHK pressure is affected.

**Tensioner (for CAD-SYNC's re-check).** No sketch dimension changed. Fillet21 R2.5 (2 edges) and Chamfer2 0.3 (10 edges)
were replaced by R3.0 fillets (Fillet22, 4 edges; Fillet23 and Fillet24, 2 edges each). Chamfer1 now covers 55 edges
(was 50). A 0.66 mm protrusion on the +y face was removed (part box y −10.1…0.0). The envelope is otherwise unchanged:
7075-T6, 15746.918 → 15548.158 mm³, 44.249 → 43.690 g.

## Functions table

| Function | Before | After | Item |
|---|---|---|---|
| Rear stop on the W300 cushion (4.3x0 noses on MidPlateV2 slot ends) | sliders flipped: noses hit 2.0 mm early, at pin B −181.52 | at pin B −183.52, the twin's rear stop | 2 |
| Drag limit of the carriage | none behind the stop (unsigned limit, 0…165.34 from the rear end) | 0.900…165.340 from the front end: blocks at B −183.52 | 2 |
| Carriage plate clearance to MidPlate2 at the stop | CAD-C: 0.5 (boss relief) | **−0.47 (overlap 2.73 mm³)**, found, not fixed | 2 (open) |
| Nut closing by the closer bushings | two 3x7.5 halves | unchanged | 3 |
| Sear nose dowel (nut catch line contact, Ø3 × 10) | missing | in A. Slider, |y| ≤ 5.0 in the cheeks | 5 |
| FrontSpacer / FrontLock spacing and bolting | 0.2 inset | flush; same bolt holes, same inner R5.8 | 7 |
| LimbClampSpacer, clamp stack spacing 5.10 | 6061, 1.696 g | PLA black, 0.779 g; same geometry | 9 |
| Slider wear material | W300 | W300 (unchanged) | 11 |
| Midarm–carriage link in Preload (`Concentric5`) | broken mate | active, nothing moved | – |

## Decisions

1. **The rear stop stays the iglidur cushion; no needs_human for item 2.** The spec asked to stop if "the real stop
   leaves the iglidur bottoming". CAD-C (audited) and DESIGN_LOCK §4 ("a new iglidur cushion for the new slot") make
   exactly that the stop. What Gabriel saw was flipped sliders plus a limit that did not limit. Alternative: treat it as a
   conflict and ask. Rejected: it would reopen a decision the lock already holds.
2. **Sliders turned back in PX2, not in the part.** A. Slider's own document had CAD-C's orientation, so only PX2's
   flexible solve was wrong. Alternatives: edit the slider sketch (a patch on a correct part), or make A. Slider rigid
   and then flexible again (moves the whole mechanism to A. Slider's saved draw pose).
3. **Limit from the path's front end, 0.900…165.340.** With an unsigned distance only a reference outside the travel
   blocks the rear end. The lower bound 1.000 sat exactly at stow and moved the lever 0.11 mm, so 0.900; the front end
   stays held by the front path's end, as it was. Alternative: a new sketch point behind the stop. Rejected: a part edit.
4. **The PlateSliderV3 / MidPlate2 clash is recorded, not cut.** The overlap is MidPlate2's 60° face and R3.5 recess
   beside the nut pivot boss. A relief there changes the wall around the frozen nut's pivot, and the cause (what changed
   after CAD-C) is not traced. Measured for the next session: first contact 0.472 before the stop, 2.73 mm³ at the stop.
5. **Closer rod kept in two pieces** (section above). Alternative: one Ø3 × 20 rod. Rejected: it crosses the open nut.
6. **Nose dowel = the existing `3x10 Dowel` part** (Ø3 × 10, TRIG-03's "Ø3 × 10 pressed in cheeks", the TIP-PIN part).
   Mated to the sear's mid plane with rotation locked: no Parallel mate in A. Slider (the CAD-D4 solver loop).
7. **PLA as a new PX2 DB material** with typical FDM values (`assumed`). The SolidWorks library PLA has no black
   appearance, and the spacer is printed.
8. **FrontBlock flush on all its outer edges** (front, top, lower slope, both corner radii), not only the front line: the
   0.2 was one offset of the whole outline, and the front corners can't move alone.
9. **PX2 not re-saved after the nose dowel.** Every Preload re-solve after an A. Slider change turns A. Cam a little
   (known under-defined in Preload, CAD-GND). The saved PX2 keeps its Preload pose, and the dowel comes in on open with
   zero errors.
10. **Concentric5 repaired.** Needed for zero rebuild errors in Preload. It was broken by Gabriel's PlateSliderV3_M edit;
    same faces, alignment flipped, no move.
11. **Scope closed at session 1 (coordinator's option (a)).** The remaining items go to CAD-GAB2B / CAD-GAB2C as proposed;
    the acceptance line "each of the nine items fixed" is met for 2, 3, 5, 7, 9 (and 11) here, the rest by those tasks.

## Split (proposed here, taken by the coordinator as CAD-GAB2B / CAD-GAB2C)

- **Session B, MirrorA. Cam and its regeneration (items 1, 10, 6, and the tip dowels of 8).** These all edit A. Cam, and
  every A. Cam edit regenerates MirrorA. Cam through PX2's MirrorComponent1. Start by checking where MirrorComponent1's
  "create opposite hand" actually stands: the API reports all 25 A. Cam children as opposite-hand, and MirrorA. Cam
  still holds `MirrorM4x12` copies.
  1. Fix the seed mates that come back over-defined (today `Coincident2` cam↔plane and `Distance1` cam↔ExtLimbClamp,
     both error 46).
  2. Swap the four M4x18 for M4x14 in A. Cam and let the mirror follow (or use plain M4x14 there).
  3. Hold the right cam like the left one (`Angle1` / `AnglePreloadCam` to its limb).
  4. Move the 3x10 tip dowels into A. Cam.
  5. Close and reopen PX2 twice.
- **Session C, carriage and midarm (item 4, the clash of item 2, the strings of item 8).**
  1. Redraw the midarm pocket from TRIG-FIX / CAD-SAFE over the trigger's travel.
  2. Relieve MidPlate2 (or the carriage plate bar) to ≥ 0.5 mm at the stop, wall to the nut pivot ≥ 2.0.
  3. Decide where the six fixed string parts belong. They span cams, nut and knobs, so no moving subassembly owns them.
- Pre-existing, for Session B: PX2 `Coincident17`, `Concentric25`, `Concentric30` (tip dowel and limb mates) come and go
  as over-defined between rebuilds in Load. `Concentric30` (limb ↔ tip dowel) and `Coincident24` were not added by
  TIP-PIN.
