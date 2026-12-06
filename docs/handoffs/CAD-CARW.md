# CAD-CARW handoff: CAR-W's carriage drawn in SolidWorks (2026-12-05)

**For Gabriel, in plain words**
- The new carriage side plates are in the CAD and rebuild cleanly, with your longer tooth (front at 8 mm) and chamfer
  kept exactly as you drew them. The middle spacer is narrowed to fit between the new heads, and the M2.5 cap screw
  replaces the M3 countersunk screw.
- Two fixes along the way:
  - The front-pin hole of the plates had disappeared in the first session's sketch edit. It is back.
  - The plates came within 0.46 mm of the nut-pivot block (MidPlate2) at the rear stop. A 0.1 mm trim under the string
    channel and a 0.05 mm smaller rear boss give 0.55 mm now.
- Not done: the groove in the middle plate that lets the carriage fold away at the front, and the pocket in the front
  spacer. With your longer tooth the groove grows by about 14 %, and it cuts the thin bridge of that plate, which is
  already too weak for the smaller groove. That bridge needs its own fix first.
- The "drag it by hand" travel test could not be done in this session (no screen control). It was checked through
  the API instead. A 30-second drag in the UI is still worth doing.

Details, tables and every part change: `docs/cad/CAD-CARW.md`. Snapshot: `data/cad_snapshots/2026-12-05_CAD-CARW_carriage.json`.
Labels: all values from CAD (nominal geometry, poses set by component transforms); nothing measured on hardware.

## Margins to the limits (rear stop B -183.52 unless stated)
| limit | value | margin |
|---|---|---|
| plates to MidPlate2 >= 0.5 over the stroke | 0.549 at the stop, 0.698 at -0.5 mm, 1.738 at full draw | +0.049 |
| wall at the nut pivot >= 2.0 | MidPlate2 R1.5 bore in R3.5 cut: 2.00 (unchanged); plate around its rear bore 2.21 | 0.00 / +0.21 |
| tooth/head to NutV2, 0-60° | >= 0.587 (CAR-W 0.575) | +0.012 on the design |
| head to BoltGuide | 0.500 (catch, mid) | 0 on CAR-W's 0.50 |
| head to body top (MidPlateV2 at \|y\| 3.9 vs 3.5) | 0.600 | as designed |
| iglidur vs plate at the stop | 0 with the closer bushings at their slot angle; 4.3x0 noses touch MidPlateV2 (the stop) | met |

Sensitivity: the MidPlate2 gap falls about 0.29 mm per mm of travel past the stop (0.549 -> 0.698 over the last 0.5 mm).
CAD-GAB2C's assumed reachable over-travel (about 0.2 mm, iglidur nose crush) would leave about 0.49 mm, and
contact would need about 1.9 mm. Nut angle, bushing angle and the screw model change no plate clearance (checked).

## Decisions
- **D1. Took Gabriel's 19:45 tooth (front x_C 8.00, Chamfer1, Fillet8) as drawn**, as the spec line says. The plates
  and the stow groove are checked with it.
- **D2. Restored Boss-Extrude1's contour selection to the backup's**, rather than adding a Cut for the front-pin hole.
  Alternative: a new cut feature. Rejected: that stacks a patch on the originating feature (DESIGN_LOCK 6), and
  restoring the backup's selection brings back the original face roles.
- **D3. MidPlate2 clearance from the plate side (Sketch1 D10 0.5 -> 0.4, D19 R4.75 -> R4.70), not from MidPlate2.**
  - Alternative: relieve MidPlate2. Rejected: its wall around the nut pivot is exactly 2.00 already (R1.5 in R3.5),
    so any cut there breaks the 2.0 limit.
  - Alternative: keep 0.4994 at the boss as "0.50 by design". Rejected: below the acceptance's >= 0.5.
  - The boss wall becomes 2.21, and the channel lip under the string window 0.40 wide.
- **D4. Front tuck-in split off: MidPlateV2 groove and FrontSpacer pocket not cut.**
  - The coordinator asked for the groove to grow so it clears Gabriel's tooth. It is sized: 66.1 mm² at 0.3 mm,
    B x -24.3…+10.0, z 4.6…23.0.
  - It is not cut. CAR-W D4 found MidPlateV2's only front bridge over 6061's 240 MPa with the 58.2 mm² groove, and
    no bridge fix exists on main. Cutting now would knowingly make an overstressed part (DESIGN_LOCK 0: safety
    margins are Gabriel's call).
  - The FrontSpacer pocket alone does not make the stowed pose clean, so it goes with the groove.
- **D5. Closer-bushing overlap read as a modelling artefact, not changed.** `Parallel14` holds the bushings at their
  stow angle. Turned to their slot angle they clear MidPlateV2 at every pose. Changing that mate is outside this task
  (idea below).
- **D6. Spacer re-located on the heads, screw re-mated to `_M`'s hole.** The old spacer sat 0.26 mm off the new screw
  axis, because the old M3 countersink located it. The screw is now concentric with `_M`'s Ø2.7 and the spacer's
  Ø2.7, and seats on the counterbore floor. Nothing else moved.
- **D7. Travel stop checked by API, not by UI drag.** This session had no desktop-control tool. Limits 0.9…165.34 put
  the pin at -183.52 and nothing overlaps there. The UI drag is left as a check, not as work.
