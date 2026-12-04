# Spec for CAD-SAFE: draw SAFE-NEW's option A (the manual safety moved forward, through the trigger's front arm)

Added 2026-12-04 by the coordinator, from SAFE-NEW's recommendation (decided under the CLAUDE.md decision rule: it keeps every function of TRIG-HW's safety and changes the fewest finished parts; Gabriel may veto).

## Work
Do `docs/handoffs/SAFE-NEW.md` §4 (CAD change list) exactly, with design-intent dimensions (DESIGN_LOCK §6, the sketch method, the CAD toolbox):
- the Ø4 H7 hole in OutPlateV2, MidPlate2, MidPlateV2 and their mirrors, located from the trigger pivot hole (6.390 ahead, 1.500 below);
- the detent anchor and the wire groove on the +y OutPlateV2 outer face (and the mirror, as CAD-D5 decision 9);
- TriggerLeft: tooth raised to z 7.70 with R1.1 blends, the keyhole pocket and slot; TriggerRight: the tooth and slot only;
- the new safety bolt, detent wire and anything else §4 lists, mated deterministically in A. Slider.

## Fixed
- **The trigger nut is ordered and frozen** (DESIGN_LOCK §3): don't touch NutV2.
- Keep the stop bolt (CAD-D5, 25 mm, fixed stop), the trigger stops and every latch contact exactly as they are. TriggerRight's old keyhole pocket stays (SAFE-NEW decision 6).
- Every existing function kept (CLAUDE.md 8a); every new internal corner ≥ R1.1 (R0.6 strict minimum), machinable lying flat.

## Checks
- Interference sweep over the trigger, sear and nut motion in Fire and Safe, and over the full cocking-lever travel (stow to rear stop): the new bolt and wire are clear of the lever everywhere; Safe blocks the trigger at SAFE-NEW's angle (1.03° nominal) and can't be engaged from 2° to 22.09°.
- Volumes before/after from CAD, nothing else moved (Load and Preload), zero rebuild errors, STEP after the last save.

## Output
`docs/handoffs/CAD-SAFE.md`, `docs/cad/CAD-SAFE.md` change log, `## Decisions`.
