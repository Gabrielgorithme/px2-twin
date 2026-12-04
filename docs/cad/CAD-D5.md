# CAD-D5 change log: the trigger's small parts from TRIG-HW 8 (2026-12-04, stopped)

Backup before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-D5_run2.zip` (orchestrator).
Snapshot: `data/cad_snapshots/2026-12-04_CAD-D5_trigger_hw.json`. Decisions: `docs/handoffs/CAD-D5.md`.
Geometry: `docs/cad/CAD-D5/trigger_d5_geometry.py` → `trigger_d5_entities.json` (every new line and arc, frame B).
Frame B (mm). Values read in SolidWorks are `from CAD`; outlines are TRIG-HW design values.

**Outcome: stopped (SolidWorks stopped answering).** Plates, liner, both trigger halves, the seven new parts and
A. Slider are saved, each with zero rebuild errors and every sketch fully defined. PX2 was **not** saved: on reopening it
after A. Slider's save, SolidWorks ran one core at 100 % and stopped answering for more than 13 minutes (lock §6: stop).
PX2 on disk is the backup's. Not done: the PX2 Load pose (below), the interference sweep over the motion, STEP exports.

## 1. Plates (TRIG-HW 8.1)

Each plate's old safety-hole cut was re-used for the new holes (its Ø3.05 circle deleted, five circles added, reamed H7
holes in one operation): OutPlateV2 Sketch7/Cut-Extrude4, MidPlate2 Sketch10/Cut-Extrude5, MidPlateV2 Sketch19/Cut-Extrude11.
The mirrors follow (MirrorStock). A ray test showed material in all three plates at every hole.

| Hole | B (x, z) | Plate sketch |
|---|---|---|
| Bush Ø6.500 H7 | (−222.8967, 6.5000) | X −6.500, Y 12.990 from the plate origin = 7.010 behind and 0.500 above the trigger pivot hole (decision 8) |
| Sear stop Ø2 H7 | (−200.0500, 14.4400) | chained from the bush centre (sketch_define) |
| Nut stop Ø2 H7 | (−191.0000, 20.2000) | " |
| Spring pin C Ø2 H7 | (−216.0000, 13.2000) | " |
| Spring pin D Ø2 H7 | (−208.0000, 12.0000) | " |

- Deleted: MidPlateV2 Cut-Extrude5 + Sketch10 (the TriggerSpringSupport Ø1.6 hole; its sketch also held unused Run 1
  geometry), and the old Ø3.05 safety hole in all three plates. The M3 pivot threads were already gone (CAD-D4).
- Detent on the +y OutPlateV2 outer face: `Detent anchor hole` Ø0.8 × 1.5 at (−218.0, 9.5); `Detent groove` 0.5 deep,
  **1.2 wide** (decision 5), upper wall z 8.6 as TRIG-HW's 0.6 groove, from the anchor to the bush hole, R0.6 corners.
  The mirror part carries the same two features on the −y plate (decision 9).
- IgliCoating: `NutPinHoleSketch` gets the Ø2 nut-stop hole (the 24 mm pin crosses the four liners); 1300.534 → 1299.022 mm³.

| Part | Volume (mm³, from CAD) | inventory_diff | flat_mill_check (z) |
|---|---|---|---|
| SliderBody_OutPlateV2 (+ mirror) | 7978.278 → 7898.482 | concave R1.525 1 → 0 (old safety hole) | new: 2 WARN R0.6 (detent groove, decision 5); the 2 FAILs are pre-existing (Boss-Extrude2/Cut-Extrude3, Boss-FrontOutline), CAD-R's |
| SliderBody_MidPlate2 | 8265.020 → 8149.690 | concave R1.525 1 → 0 | clean |
| SliderBody_MidPlateV2 (+ mirror) | 12980.473 → 12907.608 | concave R0.800 and R1.525 1 → 0 (deleted holes) | nothing new; pre-existing Cut-MidPocket R0.5 FAIL and Boss-FrontOutline FAIL (CAD-R) |

## 2. Trigger halves (TRIG-HW 8.2)

**Sketch1 (Boss-Extrude1)** gets the ring and the spring tower. Removed from it: the R10 rear-tab arc (Arc16) and D57 (it
pinned the tab end of the R4 boss arc). The R4 boss arc keeps its entity and is trimmed at the blend; the R40 rear-edge
arc was re-drawn with the same centre and radius (it would not slide). New chain, frame B:

| Entity | Centre / line | R | From → to |
|---|---|---|---|
| blend 1 (concave) | (−219.4966, 9.6059) | 1.1 | boss R4 (−218.7187, 8.8282) → cap (−220.3017, 8.8564) |
| rest-end cap | (−223.0099, 6.3354) | 3.70 | → (−226.7058, 6.5095) |
| outer arc | pivot (−215.89, 6.0) | 10.8278 | 177.303° → 195.038° |
| overtravel cap | (−222.7737, 4.1507) | 3.70 | → (−226.1592, 2.6579) |
| blend 2 (concave) | (−227.1657, 2.2141) | 1.1 | → tower line 2.65 |
| tower rear line, offset 2.65 | channel line | – | (−226.0685, 2.1359) → (−226.1770, 0.6147) |
| S-step | (−227.2742, 0.6929) / (−225.6779, −0.8209) | 1.1 / 1.1 | concave then convex, ends on the 3.15 line at t 5.5 |
| tower rear line, offset 3.15 | channel line | – | (−226.7751, −0.7427) → (−227.6729, −13.3299) |
| blend 3 (concave) | (−228.7701, −13.2516) | 1.1 | → rear edge R40 at (−227.8901, −13.9116) |

Against TRIG-HW's own model (`trig_hw.bolt_geometry` + tower union): the caps, outer arc and tower lines lie on it within
0.0003 mm. The blends and the S-step add material by design (max 0.42). The table's R3.70 rest-end cap is followed; the
union of the keyhole offset bulges 0.08 above it (decision 1). The front of the tower lies inside the blade.

| Feature | Change | TriggerLeft volume (mm³, from CAD) |
|---|---|---|
| Start | | 3357.356 |
| Fillet6, Fillet4, Chamfer3, Cut-Extrude3 (+Sketch8), Boss-Extrude2 (+Sketch7), Cut-Extrude2 (+Sketch4) | deleted (decision 2); Chamfer4 went with its scallop edge | |
| Sketch1 | ring + tower | |
| Sketch5 | one dangling relation (to the scallop) deleted; holes unchanged (held by D3–D6 from the pivot) | |
| Sketch9 / Cut-Extrude5 (blade thinning, 1.5 from the outer face) | profile re-drawn: CAD-D3's separator R5.589 about the lower M3 screw, from the front edge to 225°, then a 45° tangent exit to the rear, closed outside the part (decision 6). Re-created under its name (floor 301 mm²) | |
| Fillet7 R20 (thinning ramp), Chamfer4 0.5 (R46 floor edge + Chamfer1 edge), VarFillet1 (R1.0 on the R26 lower edge, 1.0 → 0 over the R2 tip) | re-created under their names; VarFillet1 −3.700 mm³, CAD-D3's value | |
| Chamfer1 | edge re-applied by role (`fillet_reapply`) | |
| SlotSketch / **TriggerLeft slot** | through, R4.9278–9.3278 about the pivot, caps R2.2 at the cap centres | −130.793 (= TRIG-HW area 24.912 × 5.25) |
| ChannelSketch / **Spring channel** | on the inner face, 1.95 deep: 2.9 wide from inside the slot to t 5.5, R1.1 transition, 3.9 wide, flat seat with R1.1 corners at t 31.16 (decision 3) | −211.776 (computed 211.779) |
| End | | **3531.644**, 9.924 g |

- Configuration **RightBlank** (TriggerLeft slot suppressed, 3638.2 mm³) is what TriggerRight now inserts (decision 7).
- TriggerRight: its Cut-Extrude3 (lower counterbore, offset from the thinning floor) re-pointed to the new floor face;
  new `KeyholeSketch` / **TriggerRight keyhole** (through, after the mirror): R2.08 obround from C0 (−223.0995, 6.5142) to
  the bush axis (−222.9, 6.5), groove R5.6278–8.6278 to 197.42°, cap R1.5, convex R0.3 blends. Loop vs TRIG-HW's
  keyhole: area 20.208 / 20.206 mm², max 0.037 mm (the blends). 3220.365 → **3415.089** mm³, 9.596 g.
- All sketches of both halves fully defined (`sketch_define`, nothing moved, volume unchanged by it).
- inventory_diff (both): Fillet4, Fillet6, Chamfer3 gone; Chamfer4 3 → 2 edges; concave R2.0 / R2.1 / R2.5 and convex
  R3.0 / R20 faces gone: all from the three deleted Run 1 features (decision 2).
- flat_mill_check along z: **0 FAIL** (was 1: the spot face). WARNs are CAD-D3's (four R1.05 generator corners, K R0.6).
  Every new internal corner is ≥ R1.1.

## 3. New parts (TRIG-HW 8.3), Components

| Part | Model | Volume (mm³) | Material |
|---|---|---|---|
| StopPin2x24 (×4) | Ø2 × 24, chamfers 0.2, axis part Y | 75.164 | Alloy Steel |
| SafetyStopBolt | Ø4 × 32, end chamfers 0.3, V-grooves 90° × 0.3 at **2.25 / 5.25** from the +y end (decision 4), groove Ø2.60 from 17.2 to 23.05 with 30° flanks and R0.3 roots | 364.632 | Alloy Steel |
| EccentricBush (×2) | Ø6.50 × 7.00, bore Ø4.000 offset 0.200, rim notches 1.0 × 0.8 at ±90° from the offset | 138.093 | 7075-T6 |
| TriggerPlunger | Ø2.80 × **6.50** (decision 3), 0.1 edge breaks | 39.938 | Alloy Steel |
| TriggerSpring | simple solid, tube De 3.80 / Di 2.40 × 24.66 (installed at rest) | 168.114 | Alloy Steel |
| SearSpring | simple solid: coil Di 3.0 / De 5.4 × 4.8, legs 1.2 square: S1 6.88 at −18.59°, S2 8.5 at 182.99° (decision 11) | 94.639 | Alloy Steel |
| DetentWire | Ø0.5: 6.6 leg in the groove at z 8.35, bend to the anchor, hook 1.2 into the hole | 1.716 | Alloy Steel |

Each has a Description with the TRIG-HW spec; all sketches fully defined, zero errors.

## 4. A. Slider

- Removed: TriggerSpringSupport-1 (with Concentric30, Coincident35, Angle1; the part file is kept) and Angle4.
- Added (set at the design pose by transform first, then mates already satisfied; each solve 1.8–2.1 s):
  - pins: Concentric67–70 to the OutPlateV2-1 bores, Coincident132–135 pin mid-plane on the A. Slider Right Plane (y 0);
  - bushes: Lock7 / Lock8 to OutPlateV2-1 / MirrorSliderBody_OutPlateV2-2, bore offset along the radial from the trigger
    pivot (β 0, mark to the rear);
  - bolt: Concentric71 in the +y bush bore, Distance12 +y end 5.0 out of the OutPlateV2-1 face (Fire). Read back: bolt
    centre B(−223.0962, 6.5142) = TRIG-HW's nominal + 0.0033 (CAD pivot);
  - trigger: **Tangent2**, TriggerLeft slot rest cap to the bolt; Angle4 deleted. Trigger read back at 1.5346° (moved
    4.1e-7 m);
  - plunger and trigger spring: Lock5 / Lock6 to TriggerLeft-1; sear spring and detent wire: Lock3 / Lock4 to OutPlateV2-1.
- A. Slider saved: 125 mates, none in error, none suppressed.

## 5. PX2 (not saved)

- Preload: only the trigger group moved, 4.1e-7 m. Every other component: 0.
- Load: the flexible A. Slider instance kept the bushes at their first insertion orientation (offset straight to the
  rear, before I corrected it to the radial); Lock keeps the instance's own relative pose. The bolt therefore sat 0.014 low
  and Tangent2 took its mirror root: trigger group at −1.12° instead of 1.5346°. An attempt to set the poses in Load moved
  the whole assembly 0.19 mm and flipped two sliders; it was discarded (close without saving).
- Reopening PX2 then hung SolidWorks (one core at 100 %, not responding, more than 13 min). Stopped (lock §6).

## 6. Left for the next session

1. Restart SolidWorks. Open **A. Slider alone first**. Make the trigger-rest and bush mates deterministic: put
   **Angle4 back** (TriggerLeft Front Plane to A. Slider Front Plane, 1.5346°, CAD-D4's proven mate) and delete Tangent2
   (the bolt then touches the slot end by construction, 0.000 gap); replace Lock7/Lock8 by concentric + face coincident +
   an angle mate for β, or keep the Locks and check them in both configurations. Then open PX2 and check Load/Preload
   positions against `pos0` (nothing outside the trigger may move), save.
2. Interference over the motion (trigger −1.6…22.3°, sear −34.7…+2.03°, nut −4.6…51.6°). Expected designed overlaps:
   detent wire on the bolt (0.41 preload). Watch the sear-spring leg S2 against the ring as the trigger is pulled.
3. STEP exports of the edited and new parts.
