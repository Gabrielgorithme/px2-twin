# CAD-D4 change log: pivot pins, latch parts placed and mated (2026-12-04, round 2)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-D4_run2.zip` (orchestrator).
Snapshot: `data/cad_snapshots/2026-12-04_CAD-D4_latch.json`. Decisions: `docs/handoffs/CAD-D4.md`. Frame B (mm).
Values read in SolidWorks are `from CAD`. Round 1's plate edits (sear hole, MidPlate2 R3.5 arc, mirror thread rings,
TriggerPivotPin part) are kept as saved (section "Round 1" below).

**Outcome:** A. Slider and PX2 saved with zero new rebuild errors (PX2 still shows its three pre-existing items: MirrorA. Cam-3
and the two string parts of each configuration, CAD-A3's). A. Slider: 112 mates, none suppressed, none in error. Nothing
outside the trigger moved in Load or Preload.

## 1. Why round 1 hung (read before adding mates in A. Slider)

- **A. Slider's planes are not named the usual way.** Front Plane normal **+x**, Top Plane **+z**, Right Plane **+y** (the
  plate normal; the stack mid-plane y 0). `SelectByID2("Right Plane")` therefore gives a plane parallel to the plates.
- **The latch parts' own planes are not either.** Sear: Front Plane normal = part x (B −x at rest), Right Plane normal B −z.
  NutV2 and TriggerLeft: Front Plane normal = their part x.
- Round 1's two attempts paired planes that cannot be parallel at the design pose (sear Right ∥ plate plane needed a 90°
  turn; sear Right ∥ A. Slider "Right Plane" is impossible). This session reproduced both failures: the new mate goes
  ill-defined (47), every mate of the carriage and of the free latch parts goes over-defined (46), and the failed solve
  shifted the whole plate stack by +417.7 mm in x. **No component is fixed in the standalone A. Slider**; the plate stack's
  x position hangs on the carriage path mates, so a failed solve wanders. The bad state was discarded by reloading.
- The working recipe: set the part at its design pose by transform first (numbers from TRIG-FIX, below), then add mates
  that are already satisfied, choosing planes whose normals already match. Every mate then solved in 0.4–7 s.
- Probed and rejected: "lock rotation" on a concentric does not hold an angle (a 3° kick stayed).

## 2. Assembly edits (A. Slider), in order

| Step | Edit | Check |
|---|---|---|
| 1 | Deleted M3x35-23-1 (seed) and LocalSketchPattern1 (its instances -2, -3); Concentric31, Coincident36, Concentric32 went with them. Deleted Parallel6, Parallel7 (suppressed; Parallel7 had a dead Sear entity) | rebuild 1.6 s, no error; Concentric26 carried the sear to B(−195.4327, 9.5901) with its exact rest rotation |
| 2 | NutV2-1 and TriggerLeft-1 set by transform to the TRIG-FIX rest pose: nut part x → (cos 0.749°, 0, sin 0.749°), trigger 1.5346° about B(−215.8867, 6.0) | readback: nut groove centre B(−184.1053, 25.0831) exact; sear axle hole B(−201.8642, 0.6511); TriggerLeft dowel hole z −0.8559 exact (x +0.0033 = the known −215.8867 / −215.89 pivot offset, round 1 decision 2) |
| 3 | **Parallel20**: Sear Front Plane ∥ A. Slider Front Plane. **Angle3**: NutV2 Front Plane to A. Slider Front Plane 0.749°. **Angle4**: TriggerLeft Front Plane to A. Slider Front Plane 1.5346° (MidPlateV2-1 fixed temporarily as an anchor, unfixed before the save) | each solved with no move (0.0); kick test: +2° on all three and −3° on nut and trigger, rebuild → back within 2e-15 |
| 4 | **TriggerPivotPin-1/-2/-3** (Ø3 h6 × 24): concentric with the OutPlateV2-1 nut, sear and trigger bores (Concentric58/59/60), mid-plane (pin Front Plane) on the A. Slider Right Plane = stack mid-plane y 0 (Coincident119/120/121) | pins span y ±12.0 in the ±12.5 stack; axes along y; coaxial with each part bore |
| 5 | **SearRollerAxle-1** concentric with the sear Ø2 hole, mid-plane on `Sear mid plane`; **SearRoller-1** bore concentric with the same hole, mid-plane on `Sear mid plane`; **SearNeedle-1** on `Sear mid plane`, tangent to the axle; **LocalCirPattern1**: 9 needles, 40°, about the axle | needles on r 1.500 about B(−201.8642, 0.6511) |
| 6 | **TriggerReleaseBlock-1**: mid-plane (Top Plane) on TriggerLeft's inner face (B y 0), Ø1.05 hole concentric with TriggerLeft's Ø1 dowel hole, Front Plane ∥ TriggerLeft Front Plane. **TriggerBlockDowel-1**: concentric with TriggerLeft's Ø1 hole, mid-plane on the block mid-plane | block arcs read back: R1.5 centre B(−197.3020, 0.0713), R6.0 centre B(−193.1872, −1.7504) = CAD-D3 values + 0.0033 in x (pivot offset) |

Every new part is mated to a structural part (plate, sear or TriggerLeft); the pin and the block mid-planes and the three
pose mates use the A. Slider planes, which Coincident17 and Distance11 tie rigidly to the plate frame (Decisions 1–2).
Free by design: each pin, the axle, the roller and the needle ring spin about their own axes.

## 3. Part edits (interference found and fixed)

| Part | Edit | Volume (mm³, from CAD) |
|---|---|---|
| SliderBody_SlotMaster | `MidRearRelief` D2 46.387 → **47.887**: MidPlateV2's inner-face step (|y| 5.5 behind, 3.5 ahead) moves from B x −189.4997 to **−187.9997** | (sketch master) |
| SliderBody_MidPlateV2 (+ mirror, derived) | follows (Cut-MidRearRelief) | 13049.473 → **12980.473** each (−69.0 = 1.5 × 2.0 × 23) |
| IgliCoating | new `NutPinHoleSketch` (Ø3.000 at part (−16.0, 49.9) = nut pivot, three dimensions from the origin, fully defined) + `Cut-NutPinHole` through all | 1304.068 → **1300.534** |
| FrontLock, FrontSpacer, OutPlateV2, mirror OutPlate | their inserted copy of MidRearRelief moved; no feature uses it | change 0.0, saved |

- **Sear cheeks vs MidPlateV2.** At its TRIG-FIX pivot the sear's cheek (|y| 3.5–5.25) reaches B x −188.84 at rest and
  −188.64 at catch (+2.03°): 3.159 / 4.616 mm³ into MidPlateV2's |y| 3.5–5.5 zone on each side. The reaching edge is the
  nose-dowel boss, −192.134 + 1.5 + 1.797 = −188.837, i.e. TRIG-CHK2's checked 1.797 dowel wall: the sear can't give way.
  With the step at −188.0 the clearance is **0.64** at catch and **0.57** at the sear stop's +0.78° hole tolerance
  (2.81°, hand calculation on the CAD radius 6.500 from the pivot). The step stays 0.51 from the nut bore's edge
  (−187.49) in the 2.0 mm band; the full 2.0 plate (|y| 5.5–7.5) stays around the bore, and the nut is still guided
  on ±3.5 from −188.0 forward (Decision 3).
- **Nut pin vs IgliCoating.** The four 0.5 mm iglidur liners (on MidPlate2's faces) had no hole at the nut pivot: the pin
  crossed each one (3.534 mm³ = π·1.5²·0.5); the M3 screw it replaces crossed the same spot. The bores are reamed through
  the stack in one pass (TRIG-HW §8.1), so the liner gets the same Ø3 hole (Decision 4).
- `inventory_diff` clean on MidPlateV2 and IgliCoating; MidPlateV2 `flat_mill_check`: best axis z, the same two
  pre-existing FAILs before and after (Cut-MidPocket R0.5, Boss-FrontOutline sharp corner); the moved step has no new
  internal corner. No 7075 profile was edited this round (trigger halves: CAD-D3; plates: round 1).

## 4. Interference (whole A. Slider, coincident faces not counted)

Twin angles (TRIG-HW §8.4; frame-B rotation = −angle, `hw_geom.place`).

| Pose | nut / sear / trigger (°) | Trigger parts vs neighbours |
|---|---|---|
| Rest | 0 / 0 / 0 | clean |
| Catch | −4.58 / +2.03 / 0 | clean |
| Release | 51.6 / −34.7 / 22.3 | clean |
| Sweeps, one part at a time vs every non-latch part | nut −4.58…51.6, sear −34.7…2.03, trigger −1.6…22.3 (8 steps each) | clean |

Only remaining overlaps: M3x6-1 / M3x4-1 in TriggerLeft's tapped holes, **8.097 / 7.017 mm³**, modelled threads,
pre-existing (CAD-D3 §4). Latch part against latch part is the designed contact (twin), not checked here.

## 5. Positions (PX2, every component, Load and Preload, before the first edit vs after the last save)

- Moved, all trigger parts going to the TRIG-FIX pose: Load, Sear-1 (0.818° and the new pivot); Preload, NutV2-1 (0 → 0.749°),
  TriggerLeft-1, TriggerRight-1 and their M3x4-1 / M3x6-1 (0 → 1.5346°). Every other component: 0.
- MirrorA. Cam-3's MirrorM4x12-13…16 come back as -5…8 at identical positions (the mirror feature regenerating; Gabriel's
  own pending edit). PX2 reopened from disk: within 7.4e-10 of the saved state.
- Read back in PX2, relative to OutPlateV2-1, identical in Load and Preload: sear 0°, nut 0.749°, trigger 1.5346°; pivots
  B(−195.4327, 9.5901), (−185.9867, 16.0), (−215.8867, 6.0). The latch sits in its caught (rest) pose in Preload.

## 6. Left for CAD-D5 and others

1. TRIG-HW §8.2/8.3 (trigger slot, keyhole, spring tower, safety bolt, bushes, stop and spring pins, springs, plunger, detent)
   and §8.1's deletes (TriggerSpringSupport holes, old safety hole). **Angle4** (trigger rest) is the stand-in for the
   bolt contact: when CAD-D5 adds "TriggerLeft slot rest end tangent to the bolt", it replaces Angle4. TriggerSpringSupport-1
   and its three mates are still in place.
2. Sear return-spring seat (CAD-D2 item 3) goes with the sear spring (CAD-D5).
3. Load/Preload strings: still failing on CAD-A's cam edges and NutV2 (CAD-A3).
4. Assembly Sketch1 in A. Slider (the old screw pattern's points) is now unused; not deleted.

# Round 1 (2026-12-03, partial: stopped)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-D4_run2.zip` (64.8 MB, made by the
orchestrator at 23:22). Snapshot: `data/cad_snapshots/2026-12-03_CAD-D4_plates.json`. Decisions:
`docs/handoffs/CAD-D4.md`. Frame B (mm). Values read in SolidWorks are `from CAD`.

**Outcome: stopped.** SolidWorks stopped answering on the first latch pose mate in `A. Slider` (one core at 100 %,
"not responding", more than 15 min). DESIGN_LOCK section 6 says to stop at once in that case. The part edits below
were saved one by one, each with zero rebuild errors. **Nothing in `A. Slider` or `PX2` was saved.**

### 1. Saved (parts)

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

### 2. Not saved (lost when SolidWorks is closed): A. Slider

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

### 3. State on disk now
- **PX2/A. Slider:** unchanged from the backup.
- **Plates:** the sear hole has moved. Concentric26 (Sear to the OutPlateV2 sear hole face) and Concentric32 (screw
  M3x35-23-2 to the same face) will carry the sear and that screw to the new pivot at the next rebuild. The other mates
  are unaffected.
- **Not verified:** a full PX2 rebuild with the new plates, and positions after that rebuild. If the next session finds
  an error it cannot place, restore the five plate files from the backup zip and delete nothing:
  `TriggerPivotPin.SLDPRT` is a new, unreferenced file.

### 4. Still to do (CAD-D4 acceptance and handed-over items)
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
