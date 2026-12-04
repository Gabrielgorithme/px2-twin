# CAD-D4 handoff: pivot pins, latch parts placed and mated (2026-12-04, round 2)

Status: **ready**. The three Ø3 h6 × 24 pivot pins sit in their H7 plate bores, coaxial with the nut, sear and trigger
bores. The latch parts of design A are in A. Slider and mated: the one-piece steel nut, the sear with its roller, axle and
9 needles, both trigger halves, the release block and its dowel. Nut, sear and trigger are held in the TRIG-FIX
rest (caught) pose by mates. Interference is clean at catch, rest and release and over each part's travel. Two
neighbours were changed for that: MidPlateV2's inner-face step and a pin hole in the iglidur liner. Nothing outside the
trigger moved in Load or Preload. Change log: `docs/cad/CAD-D4.md`. Snapshot:
`data/cad_snapshots/2026-12-04_CAD-D4_latch.json`.

Round 1 (12-03) moved the sear hole in the plates, grew the MidPlate2 front arc to R3.5, removed the mirror thread
rings and made TriggerPivotPin. It stopped when SolidWorks hung on the first pose mate. Cause, found this round:
A. Slider's and the latch parts' reference planes are not oriented the way their names suggest (CAD-D4.md §1).

## Decisions

### Round 2 (2026-12-04)

1. **Rotation mates against the A. Slider Front Plane, not a plate plane.**
   - The coordinator's note forbids rotation mates against a plate plane. The A. Slider Front Plane is rigidly the plate
     frame: Coincident17 and Distance11 tie MidPlateV2 to the A. Slider planes, and Coincident105 already holds the nut
     this way.
   - So Parallel20 (sear 0°), Angle3 (nut 0.749°) and Angle4 (trigger 1.5346°) give the same pose relative to the plates.
     Read back in PX2, Load and Preload: 0 / 0.749 / 1.5346° relative to OutPlateV2-1.
   - The latch parts themselves are carried by structural parts (sear and nut on the OutPlateV2 bores, trigger on its
     bore). Every new part is mated to the sear, TriggerLeft or a plate.
   - Round 1's hang came from impossible plane pairings, not from plate planes as such (§1 of the log). Re-pointing the
     three mates to OutPlateV2-1's own plane would now likely solve; it was not tried, against the note. Gabriel can ask
     for it.
   - Alternatives: contact mates between latch parts (they would take the angle from a CAD contact, not from TRIG-FIX);
     lock rotation (holds no angle, tested).
2. **Pins located axially on the stack mid-plane (A. Slider Right Plane, y 0)**, the way Coincident105 places the nut.
   - A distance to the OutPlateV2 front plane was tried first and went ill-defined (wrong plane normal, the same naming trap).
   - Each pin is concentric with the OutPlateV2-1 bore and spans y ±12.0 inside the ±12.5 stack.
   - The pins, axle, roller and needle ring are left free to spin about their own axes (axisymmetric bought parts).
3. **MidPlateV2's inner-face step moved from B x −189.5 to −188.0** (SlotMaster `MidRearRelief` D2 46.387 → 47.887).
   - At its TRIG-FIX pivot the sear's cheek reaches −188.64 at catch, 4.62 mm³ into MidPlateV2 on each side.
   - The reaching edge is the nose-dowel boss, whose 1.797 wall TRIG-CHK2 checked; the pivot is fixed by TRIG-FIX. The
     plate step is the one thing free to move.
   - Clearance after the move: 0.64 at catch, 0.57 at the sear stop's tolerance end.
   - The step stays 0.51 behind the nut bore's edge in the 2.0 mm band. The 2.0 mm plate (|y| 5.5–7.5) keeps a full
     ring around the bore. The nut stays side-guided at ±3.5 over its front.
   - Edited in the slot master, the single source for that sketch: only MidPlateV2 and its mirror change (−69.0 mm³ each).
   - Alternatives:
     - trim the sear cheek: breaks a checked wall;
     - a local notch around the boss only: leaves the same 0.5 ledge at the bore, with two more internal corners to mill;
     - a larger step (−187.6): eats into the bore.
4. **Ø3 hole in IgliCoating at the nut pivot** (new cut feature, fully dimensioned from the origin).
   - The 0.5 mm liners had no hole there, and the pin crossed all four (3.534 mm³ each). The M3 screw it replaces did the
     same.
   - TRIG-HW §8.1 reams the bores through the stack in one pass, so the liner gets the hole. One feature fixes all four
     instances (same in-plane point in each).
   - Alternative: shorten the pin to stop short of the liner. That would lose bearing in MidPlate2 and change TRIG-HW's
     24 mm pin.
5. **Needles as a circular component pattern** (LocalCirPattern1, 9 × 40° about the axle). The seed sits on the sear
   mid-plane, tangent to the axle. Alternative: nine separately mated needles, with nothing to stop them overlapping.
6. **Angle4 is the trigger's rest mate until the safety bolt exists.** TRIG-HW §8.4 wants the TriggerLeft slot end tangent
   to the bolt; the slot and the bolt are CAD-D5. Angle4 holds the same 0.000° rest (TRIG-HW §2) and is to be replaced
   there.

### Round 1 (2026-12-03)

1. **Pin fit: TRIG-HW's H7 plate bores with Ø3 h6 pins bonded into the plates.**
   - The acceptance line still says h5/H6 (CAD-D decision 7). TRIG-HW (audited, established) superseded that with H7/h6
     bonded into the plates under about 50 N latch load: 0.69 mrad of tilt against 1.28.
   - The geometry is the same (Ø3.000 nominal). Only the callout differs, and it is written in the pin's Description.
   - Alternative: draw h5/H6. That would contradict a newer audited result.
2. **Trigger pivot hole stays at plate Y 20.000, i.e. B −215.8867, not −215.89.**
   - The 3.3 µm difference is inside the 0.01 mm table tolerance and far inside the H7 band.
   - The plate dimension stays a round 20.000 from the plate datum. The trigger part keeps its origin at the TRIG-FIX
     pivot and is located by its bore.
   - Alternative: re-dimension the hole to 19.9967. That gives a non-round value and moves nothing that matters.
3. **Sear hole located from the plate origin (9.5901 and 40.454) in each plate's single-circle sketch.**
   - This replaces the Run 1 `fixed` centre (and, in MidPlateV2, a construction line between two fixed points).
   - The plate origin is the datum the plate's main sketch uses for the nut and trigger holes.
   - Alternative: convert the nut-hole edge and dimension from it. That adds an external reference in a cut sketch for
     no gain.
4. **MidPlate2 front arc grown to R3.5** (table 3.7: "if the CAD-C relief allows").
   - It does. The arc clears the R5.25 relief circle by 1.55. The relief cut is unchanged, so the carriage boss keeps
     its 0.5 clearance. The only corners are convex.
5. **Mirror OutPlate Boss-Extrude1 deleted rather than suppressed.**
   - Its only function was the M3 thread for the pivot screws, and TRIG-HW §8.1 says delete it.
   - A suppressed feature would stay as dead geometry in a part Gabriel machines.
   - Files are never deleted; this is a feature inside a part.
