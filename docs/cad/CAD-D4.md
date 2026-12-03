# CAD-D4 change log: plates, pivot pins, assembly (2026-12-03, partial: stopped)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-D4_run2.zip` (64.8 MB, made by the
orchestrator at 23:22). Snapshot: `data/cad_snapshots/2026-12-03_CAD-D4_plates.json`. Decisions:
`docs/handoffs/CAD-D4.md`. Frame B (mm). Values read in SolidWorks are `from CAD`.

**Outcome: stopped.** SolidWorks stopped answering on the first latch pose mate in `A. Slider` (one core at 100 %,
"not responding", more than 15 min). DESIGN_LOCK section 6 says to stop at once in that case. The part edits below
were saved one by one, each with zero rebuild errors. **Nothing in `A. Slider` or `PX2` was saved.**

## 1. Saved (parts)

Plate frame: part X = −z_B, part Y = x_B + 235.8867 (plate origin at B(−235.8867, 0) in Load).

| Part | Edit | Volume (mm³, from CAD) |
|---|---|---|
| SliderBody_OutPlateV2 | Sketch2 (Cut-Extrude1, sear pivot Ø3): the `fixed` centre is replaced by 9.5901 and 40.454 from the plate origin, so the hole sits at the TRIG-FIX sear pivot **B(−195.4327, 9.5901)**. It was at (−195.0897, 14.3135). Sketch7 (old safety hole, under-defined) is now fully defined by `sketch_define` | 7978.278 → 7978.278 |
| SliderBody_MidPlateV2 | Sketch2: the construction line between two fixed points, with the centre 5 mm along it, is replaced by the same two dimensions from the origin. Sketch18 is now fully defined (`sketch_define`, nothing moved) | 13049.473 → 13049.473 |
| SliderBody_MidPlate2 | Sketch4 (Cut-Extrude3): sear hole moved the same way. Sketch3 (Cut-Extrude2): **front arc Ø5 → Ø7 (R2.5 → R3.5)**, table 3.7, so the wall around the nut bore goes from 1.0 to **2.0**. Sketch1 and Sketch7 are now fully defined | 8211.848 → 8265.020 |
| MirrorSliderBody_OutPlateV2 | Boss-Extrude1 deleted. It held the three Ø2.5 M3 thread rings that filled the mirrored Ø3 pivot holes; pins now replace the screws (TRIG-HW §8.1 "delete M3 pivot-screw threads"). All three pivot holes are Ø3 through | 7991.237 → 7978.278 |
| MirrorSliderBody_MidPlateV2 | none (follows the master) | 13049.473 |
| **TriggerPivotPin** (new, Components) | Ø3.000 × 24, mid-plane on the Front Plane, 0.3 × 45° chamfers. Alloy Steel. Description: Ø3 h6 × 24 through-hardened, bonded in H7 plate bores (TRIG-HW §5.1, §8.1) | 168.854 (1.30 g) |

Checks after each save (`part_check`, `inventory_diff` against the before-inventory, `save_verified`):
- zero rebuild errors in all five plates; no under-defined sketch left in any of them;
- inventory_diff lines, all intended: MidPlate2 convex R2.5 → R3.5; mirror OutPlate concave R1.25 × 3 → 0 (thread rings);
- `flat_mill_check` along z on MidPlate2: no item (the R3.5 arc and the R5.25 rear-stop relief leave only convex corners);
- least wall from the new sear hole: 2.834 to the old Ø3.05 safety hole (all three plates), 4.43 to MidPlateV2's
  rear relief;
- the R3.5 arc stays 1.55 clear of the CAD-C R5.25 relief circle (centres 10.30 apart). Nut bore to relief: 3.55,
  unchanged.

Sketch notes:
- `sketch_define` put 4 dimensions on two isolated points and 1 on a free construction line in MidPlate2 Sketch1. Those
  are Run 1 left-overs, flagged by the tool ("a supprimer ?"). They are not deleted: unclear, ask Gabriel.
- OutPlateV2 Sketch7 keeps its Run 1 `fixed` centre. TRIG-HW §8.1 deletes this hole when the safety bolt is drawn.

## 2. Not saved (lost when SolidWorks is closed): A. Slider

These were done in memory, in order, and are **not on disk**:
1. M3x35-23-1/2/3 removed (pins replace them).
2. Parallel6 and Parallel7 deleted. Both were suppressed, and Parallel7 had a dead Sear entity.
3. First pose mate: Parallel between Sear `Right Plane` and OutPlateV2-1 `Top Plane`. It came back ill-defined
   (error 47), and every other mate in A. Slider was flagged over-defined (46). The mate was deleted (back to zero
   errors). The second attempt (Sear `Right Plane` parallel to the A. Slider `Right Plane`, as Parallel7 was) hung
   SolidWorks.

What this tells the next session:
- In the `A. Slider` window the latch parts sit at rotation 0 (identity rows). In PX2 Load they sit at 0.749° (nut),
  0.818° (sear) and 1.5346° (trigger): the subassembly is flexible in PX2.
- With the old screws gone, Concentric26 already brings the sear to B(−195.4327, 9.5901) with its exact TRIG-FIX
  rotation (rows [−1 0 0; 0 0 −1; 0 −1 0]).
- Read Coincident105 (NutV2 to an A. Slider plane) and the path mates before adding orientation mates. A rotation mate
  against a plate plane over-defines the solve.

## 3. State on disk now
- **PX2/A. Slider:** unchanged from the backup.
- **Plates:** the sear hole has moved. Concentric26 (Sear to the OutPlateV2 sear hole face) and Concentric32 (screw
  M3x35-23-2 to the same face) will carry the sear and that screw to the new pivot at the next rebuild. The other mates
  are unaffected.
- **Not verified:** a full PX2 rebuild with the new plates, and positions after that rebuild. If the next session finds
  an error it cannot place, restore the five plate files from the backup zip and delete nothing:
  `TriggerPivotPin.SLDPRT` is a new, unreferenced file.

## 4. Still to do (CAD-D4 acceptance and handed-over items)
1. Three TriggerPivotPin instances: concentric with the plate holes; mid-plane 12.5 from the OutPlateV2-1 Front Plane.
2. Latch pose mates: sear 0° and nut 0.749° to the TRIG-FIX rest pose, trigger 1.5346° (CAD-D1 §5.1, CAD-D2 §4.1,
   CAD-D3 §6.2). These replace Parallel6/7: no suppressed trigger mate may remain.
3. Place SearRollerAxle (concentric with the sear Ø2 hole, mid-plane on `Sear mid plane`), SearRoller, 9 SearNeedle,
   TriggerReleaseBlock (TriggerLeft in-plane planes, z 0 = TriggerLeft z −5.25) and TriggerBlockDowel (concentric
   with the TriggerLeft Ø1 hole).
4. Interference at catch (nut −4.6°, sear +2.03°), rest (0, 0, 0) and release (trigger 22.3°, sear −34.7°, nut 51.6°),
   twin angles (TRIG-HW §8.4).
5. Position snapshot before and after in Load and Preload. The pre-task one is in this session's scratch, not
   committed; take it again from the backup state.
6. Not in the frozen acceptance, but the lock and TRIG-HW §8 give them to CAD-D4: trigger ring, slot, keyhole and
   spring tower; Ø6.5 bush bores; stop pins and spring pins; detent; safety bolt, bushes, plunger and springs;
   TriggerSpringSupport retired. The "insert" of the acceptance no longer exists: the nut is one steel piece
   (CAD-D1).
