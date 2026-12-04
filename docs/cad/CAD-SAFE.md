# CAD-SAFE change log: SAFE-NEW option A drawn (2026-12-04)

The manual safety now goes through the trigger's front arm at B(−209.50, 4.50) (SAFE-NEW §4). Frame B, mm.

- Snapshot: `data/cad_snapshots/2026-12-04_CAD-SAFE_safety.json`.
- Decisions: `docs/handoffs/CAD-SAFE.md`.
- Backups:
  - `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-SAFE_run2.zip`, taken before the first edit.
  - `..._run2_round2.zip`, taken before round 2. Round 2 made no edit.
- Round 1 (16:03–16:44) drew and saved every part and the mates. It hit the time limit before it wrote anything in git.
- Round 2 re-read every part against SAFE-NEW §4, ran the checks and sweeps below, exported STEP and wrote these files.

## Parts edited (each part: zero errors, every sketch fully defined)

| Part | Edit | Volume mm³ before → after |
|---|---|---|
| SliderBody_OutPlateV2 | Ø4 hole added to the existing through-cut sketch (Sketch7, Cut-Extrude4): D16 Ø4, D17 4.5, D18 26.39 from the plate origin, i.e. 1.500 below and 6.390 ahead of the trigger pivot hole at plate (−6, 20). New `SafetyDetentAnchorSketch`: Ø0.9 through at B(−197.50, 5.60). New `SafetyDetentGrooveSketch`: 1.6 wide with R0.8 ends, 0.9 deep, from the anchor to B(−209.50, 6.57) | 7898.482 → **7854.671** |
| MirrorSliderBody_OutPlateV2 | follows (MirrorStock); same features (CAD-D5 decision 9) | 7898.482 → **7854.671** |
| SliderBody_MidPlate2 (both instances) | Ø4 hole in Sketch10 (Cut-Extrude5), same three dimensions | 8149.690 → **8111.991** |
| SliderBody_MidPlateV2 | Ø4 hole in Sketch19 (Cut-Extrude11), same three dimensions | 12907.608 → **12882.475** |
| MirrorSliderBody_MidPlateV2 | follows | 12907.608 → **12882.475** |
| TriggerLeft | **Tooth**, an edit of Sketch1: front-arm top Line17 at **1.70 from the pivot** (D34), parallel to the old flat. R1.1 blends Arc57/Arc58 (equal) run into the R4 boss and the R5 horn arc. The horn arc Arc59 was redrawn and keeps the old Arc3 dimensions (R5, 2.476209, 4.612991, 5.442). **Keyhole** (`SafetyKeyholeSketch`, through): about the pivot, located 6.39 / 1.5 from it (r 6.564). Pocket R2.08 with caps at B(−209.541, 4.322) and (−209.495, 4.511), i.e. −14.81 / −13.11°. Slot R1.5 to B(−209.411, 7.071), +9.39°, open through the tooth top. Waist R0.3. **Slot** (`SafetySlotSketch`): 3.00 wide, −14.81 … +9.39° | 3528.426 → **3475.531** (9.766 g) |
| TriggerRight | derived from TriggerLeft (stock + Mirror1). It gets the tooth and the 3.00 slot only. Its old keyhole is kept (SAFE-NEW decision 6). No TriggerRight feature edited | 3411.871 → **3383.294** (9.507 g) |
| SafetyBolt (new) | Revolve-Bolt + R0.3 groove roots. Ø4 × 32.0, 0.3 end chamfers. 90° V-grooves 0.5 deep at 2.40 (Safe) and 5.40 (Fire). Neck Ø2.60 from 11.95 to 23.05, shoulders 30° from the radial face. The red band 2.9–4.8 is a paint callout in the Description | **311.677** (2.40 g) |
| SafetyDetentWire (new) | Ø0.8 swept: leg 12.0 along −x and 0.97 up to the bolt contact B(−209.50, 6.57), free end 0.4, hook 1.5 into the anchor. Drawn seated in the Fire V-groove; the 0.5 preload is set on assembly | **6.921** (0.053 g) |

Cap centres agree with SAFE-NEW §4 within 0.003. That is the CAD pivot (−215.8867) against the drawing pivot (−215.89).

**`inventory_diff` against the before-inventory, every line explained.**
- Plates: no line.
- TriggerLeft (TriggerRight shows the same lines, inherited):
  - "Fillet1 disappeared (R0.25, 1 edge)" and "convex R0.25 faces 1 → 0": Fillet1 rounded the convex top edge of the horn wall at part (9.0, −2.0). The tooth top (part y −1.70) runs into the R5 horn arc through the R1.1 blend, so that wall and its edge no longer exist. Fillet1 was deleted (decision 3).
  - "concave R1.05 faces 4 → 2": the old flat's two corner blends, now the tooth's R1.1 blends.
  - "plane faces 30 → 29": the old flat and the horn wall, replaced by the tooth top.

**`flat_mill_check(d, "all")`, best axis z (the plate and trigger thickness), new features only:**
- Groove ends R0.8: WARN, Ø1.6 mill. This is SAFE-NEW's strict class, ≥ R0.6.
- Keyhole R2.08 / R1.5 and tooth blends R1.1: no item.
- R0.3 waist blends: convex.
- The FAILs on the best axis are all on features that were there before: OutPlateV2 Boss-Extrude2/Cut-Extrude3 and FrontOutline, MidPlateV2 FrontOutline and the MidPocket R0.5. They are CAD-R's.

## Assembly (A. Slider, saved in round 1)
- **SafetyBolt-1:**
  - Concentric74 with the SliderBody_OutPlateV2-1 hole.
  - Distance79: +y end 5.00 from that plate's outer face, so the end sits at y 17.50 (Fire).
  - Rotation about its own axis is free; the bolt is axisymmetric (decision 5).
- **SafetyDetentWire-1:** Distance76/77/78, three plane distances to SliderBody_OutPlateV2-1. No Parallel mate.
- **What's Wrong:**
  - A. Slider: none.
  - PX2: only MirrorA. Cam-3, the warning recorded before this task (CAD-FIX; Gabriel's own MirrorA. Cam edit).
- **Positions:** PX2 Load and Preload, 240 components, identical (≤ 1e-7) to the snapshot taken before the mates. The one difference: MirrorA. Cam-3 renamed its mirrored M4x12-49…52 to 57…60 when it regenerated. Their transforms are the same.
- **PX2 not re-saved in round 2.** Its dirty flag comes only from round 2's configuration switches.

## Interference (PX2, body copies intersected, coincident faces not counted)

Frame check first: SafetyStopBolt shifted +0.5 / +1.0 in y against PlateArm gives 0.0106 / 0.295 mm³. Those are CAD-D5's numbers.

| Sweep | Result |
|---|---|
| New parts at rest vs all 222 leaf components | bolt and wire touch only each other (2e-5 mm³, wire seated in the V-groove) |
| Lever α 7.0 … 139.7° (17 poses). Crank plates, ArmSpacer, dowels and screws turned about the lever pivot, against the bolt in Fire and in Safe and against the wire | **0 everywhere**. Margin at stow: the bolt moved 5.0 down is still clear and touches at 5.5 (SAFE-NEW: 5.03). No contact for 7 mm moves in −x, −x−z, −x+z and +z at α 7, 15, 30, 60, 90 |
| Trigger in Fire, −1.6 … 22.3° (11 poses). TriggerLeft, TriggerRight, release block and dowel against every other A. Slider part | The bolt and the wire are never touched. Everything else is as CAD-D5 recorded: stop bolt past rest (−1.6°, 2.413 mm³) and from overtravel (20.51°, 0.0011); pivot pin 1e-4; the M3x4/M3x6 modelled threads (7.02/8.10 at rest); the sear roller held at the latch pose (0.75 at −1.6°, 0.013–0.021 at 22.09–22.3°), identical with the pre-edit TriggerLeft. Sear spring on pin D: no contact |
| **Safe** (bolt 3.0 toward −y) | first trigger contact at **1.074°** (bisection 1.0739–1.0740). SAFE-NEW: 1.034 (decision 4) |
| Safe engages at rest −1.6, −0.22, 0, +0.10° | yes (pushes of 0.5, 1, 2 and 3 are all clear) |
| **Interlock:** push toward Safe with the trigger at 1.2, 1.5, 2, 5, 10, 15.3, 18, 20.51, 22.09° | refused at every angle: the shoulder meets the jaws after **0.5–0.75** of the 3.0 push |
| Over-push | past Safe: stops 2.6–2.7 further on, at TriggerRight (SAFE-NEW 2.55). Past Fire: stops at 0.4–0.5, at TriggerRight (SAFE-NEW 0.3) |
| Sear 2.03 … −34.7° (9 poses): sear, roller, axle, needles | never reach the bolt (Fire or Safe) or the wire. Their overlap with TriggerLeft (trigger held at 0, 1.074 or 22.3°) is identical with the pre-edit TriggerLeft |
| Nut −4.6 … 51.6° (7 poses) | NutV2 never reaches the bolt, the wire or the trigger halves |

## Unchanged, checked
- NutV2.SLDPRT: SHA-256 9614f194cbad90b3…, the frozen file (lock §3).
- SafetyStopBolt.SLDPRT: byte-identical to the backup.
- Eccentric bushes, DetentWire, Sear, release block: file dates before the task.
- TriggerLeft's stop slot, spring channel, block recess, dowel hole and finger groove: no `inventory_diff` line.

## STEP (exported after the last save)
`OneDrive\PX2\STEP\`, as `.step`:
- the plates: SliderBody_OutPlateV2, MirrorSliderBody_OutPlateV2, SliderBody_MidPlate2, SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2;
- the trigger halves: TriggerLeft, TriggerRight;
- the new parts: SafetyBolt, SafetyDetentWire.
