# CAD-D4 handoff: plates and pivot pins saved, assembly not done (2026-12-03)

Status: **needs_human**. SolidWorks stopped answering on the first latch pose mate in `A. Slider`: one core at 100 %,
"not responding", more than 15 min. DESIGN_LOCK §6 says stop at once. Saved and clean:
- the sear pivot hole moved to the TRIG-FIX pivot in the three plates;
- the MidPlate2 front arc R3.5;
- the mirror OutPlate thread rings removed;
- a new TriggerPivotPin part.

The assemblies were not saved. Change log and what is left: `docs/cad/CAD-D4.md`.

## Decisions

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
