# DRYFIRE-PARTS-CAD: the slim cable mount, its knob and M8 screw are in his CAD

## Result (session 1, 2026-12-25)
Status: ready.
- **Saved in his CAD:** `Tensioner`, `CableKnob`, new `Fasteners/M8` (shoulder screw, washer, nut), `A. Handles`, `PX2`. 0 rebuild errors and 0 warnings after a rebuild in Load and Preload, read back from disk. No other file changed.
- **Backup:** `C:/Users/gabri/OneDrive/PX2/_backups/PX2_backup_2026-12-25_CAD-RESYNC-LAST_run2.zip`.
- **Shape = what was solved:** the drawn arm's own export was solved again, because its edge ends differ from `Tensioner_slim.step` by up to 1.1 mm (edge breaks only). The saved file against that export: 0.000 mm.
- **5050 N dry fire (simulated on assumed loads): worst spot u 0.81**, the middle pocket's corner, 372 MPa on the finest mesh; slot edge 0.79, rear corner 0.75, arm's front edge 0.70. Target 0.85.
- These are on the high side: that mesh's uneven groove also pulls the arm down by 30 N, where the real cable climbs 0.10 deg (9 N up). The fine whole mesh pulls 20 N up and gives 307 at the rear corner; both come to 322 to 323 at 0 N. A cable pulling 1 deg *down* (88 N more) would put that corner at 422 MPa (u 0.92), so the groove's height matters.
- Lower right clamp back in place: 7.85 mm at all four corners, Load and Preload.
- **Open point, for the coordinator: only with the knob at the front end of its take-up slot, as drawn.** Moved back to take up a long cable, the same dry fire loads the plate's
  middle and rear corner harder: pocket 418 MPa 1 mm back, 462 (yield 460) 2 mm back, 814 at the rear end; target passed from about 0.4 mm. The arm alone, linear, scaled (12 % off the
  contact solve at the front). A real shortfall of ledger #28 for a used slot, not solved before. Meanwhile set the cable's length by twisting (0.49 mm a turn, `BUILD-STRINGS`), knob at the front.

Check first: `docs/cad/DRYFIRE-PARTS-CAD/CHANGE_LOG.md` (sketch, edit and patch tables), `drawn_sub.json` (second meshes), the 1.6 mm hole's reason.

## Numbers
| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Saved Tensioner against the solved export | 0.000 mm | 0.02 | - | measured in CAD | `compare.py` |
| Saved CableKnob against its export; export against the solved knob | 0.000; 0.011 mm | 0.02 | - | measured in CAD | same |
| Height; mass, mount / knob | 14.0 mm; 74.7 / 1.80 g | 14.5 | - | measured in CAD | `data/cad_snapshots/2026-12-25_DRYFIRE-PARTS-CAD.json` |
| Slot edge, 5050 N | 362 / 360 MPa | 391 (0.85), 460 yield | 0.79 | simulated, two densities | `docs/dryfire/parts/drawn.json` |
| Middle pocket's corner | 341 / 363 / 372 MPa | 391 | 0.81 | simulated, last two 2.5 % apart | `drawn_sub.json` |
| Rear corner, top edge | 347 / 347 / 347; whole fine mesh 307 | 391 | 0.75 | simulated, converged; the 307 is the 50 N of vertical pull between the meshes | same |
| Arm's front edge at the root | 322 / 322 / 323 | 391 | 0.70 | simulated, converged | same |
| Knob, groove; screw, thread core | 267 / 268; 399 / 425 MPa | 391; 1080 | 0.58; 0.39 | simulated, two densities | `drawn.json` |
| Pocket at 5350 N (worst case), scaled | 394, on the high side as above | 460 | 0.86 | hand scaling of the 5050 N solve | - |
| Slot edge at 5350 N | 386 | 460 | 0.84 | simulated on `w13`, one density | `tens.json` w13_5350 |
| Pocket / rear corner, knob 0, 1, 2, 7.2 (bend), 12 mm (rear end) back | 372, 418, 462, 683, 814 / 347, 364, 387, 513, 608 MPa | 391; 460 yield | 0.81 to 1.77 | simulated, arm alone, linear, one density, scaled | `drawn_sub.json` |
| Climb of the cable from knob to cam | 0.10 deg, 9 N | - | - | measured in CAD | `drawn_sub.json` |
| Safety button to the arm | 2.50 mm | aim 2 | - | measured in CAD | change log |
| Axle to clamp origin, four corners | 7.85 mm | 7.85 | - | measured in CAD | snapshot |

Old against new: `docs/cad/DRYFIRE-PARTS-CAD/old_new.png`; the table is in the change log.

## Decisions
- 2026-12-25 Decided: leave out the 1.6 mm hole; alternative keep it (u 0.89 at its edge); why: it fits the old sear spring's M2 screw, gone since the torsion spring. Inferred from dates and Run 1's sear, not written down.
- 2026-12-25 Decided: solve the drawn arm instead of copying the FE model's edge ends; why: the ends of a hand or cutter chamfer are not worth features, and the solve shows they change nothing (slot 362 both, rear corner 347 both).
- 2026-12-25 Decided: second meshes as submodels of the three spots; alternative the whole fine model; why: 1 min against 54 min on Winder, and finer at the spot.
- 2026-12-25 Decided: the rear corner rib's lower edge stays unbroken in the CAD (obtuse, break it by hand); why: a round there cut into the rib.
- 2026-12-25 Decided: outer round of the arm's root R3.95, not 4.0; why: SolidWorks cannot build 4.0 against its neighbour; it is in the solved export.
- 2026-12-25 Decided: M8 parts as new files made from his M6 ones; the M6 files stay.
- 2026-12-25 Decided: clamp group corrected in PX2 (rigid, then flexible), not in `MirrorA. Cam`; why: it was right there already.
- 2026-12-25 Decided: the drawn cables are left to CAD-RESYNC-MOUNT or a string task; why: outside this task's parts; CAD-RESYNC-MOUNT takes the cable's new end point into the twin.
- 2026-12-25 Decided: save the approved shape although a used take-up slot is not covered; why: it is stronger than the part it replaces at today's place and he approved it; a new shape needs its own proof and his look.

## Limits of this
- Not finished: the contact solve with the knob at the slot's rear end (`drawn_rear`: solving on Winder since 16:06, cache key `c3c6ae27e3ff50aa`; `python -m docs.dryfire.parts.drawn drawn_rear` reads it once done) and at 5350 N; the arm-alone solve and scaling stand in.
- `MirrorA. Cam` sits rolled by 0.14 deg in Preload, as before: the left side has the mate `ClampRollPreload`, the right side none. Not touched.
- The cable's 1 mm higher end and 2.4 mm longer path are not in the twin yet: CAD-RESYNC-MOUNT.
