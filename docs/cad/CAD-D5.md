# CAD-D5 change log: the trigger's small parts from TRIG-HW 8 (2026-12-04, round 4)

Backups: `OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-D5_run2.zip` (before round 1), `..._CAD-D5_run2_round2.zip`
(before round 3) and `..._CAD-D5_run2_round3.zip` (before round 4), all by the orchestrator.
Snapshot: `data/cad_snapshots/2026-12-04_CAD-D5_trigger_hw.json`. Decisions: `docs/handoffs/CAD-D5.md`.
Geometry: `docs/cad/CAD-D5/trigger_d5_geometry.py` → `trigger_d5_entities.json` (every new line and arc, frame B).
Frame B (mm). Values read in SolidWorks are `from CAD`; outlines are TRIG-HW design values.

**Outcome: done.** Every part, A. Slider and PX2 are saved, with zero rebuild errors, every sketch fully defined and no
suppressed or erroring mates. Nothing outside the trigger moved in Load or Preload, and STEP is exported after the last
save. The interference sweeps over the trigger, sear, nut and lever motion are clean apart from designed contacts.
- Rounds 1–2 (sections 1–5) did the parts.
- Round 3 (sections 6–7) fixed the mates, ran PX2 and the sweep. It found the bolt ends inside the lever's crank plates.
- Round 4 (section 8) applies Gabriel's decision (a): the bolt is 25.0 long and flush, a fixed stop only. It also
  replaces the last Lock mates.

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
| End | | 3531.644, 9.924 g (round 3 seat reliefs: **3528.426**, 9.915 g) |

- Configuration **RightBlank** (TriggerLeft slot suppressed, 3638.2 mm³) is what TriggerRight now inserts (decision 7).
- TriggerRight: its Cut-Extrude3 (lower counterbore, offset from the thinning floor) re-pointed to the new floor face;
  new `KeyholeSketch` / **TriggerRight keyhole** (through, after the mirror): R2.08 obround from C0 (−223.0995, 6.5142) to
  the bush axis (−222.9, 6.5), groove R5.6278–8.6278 to 197.42°, cap R1.5, convex R0.3 blends. Loop vs TRIG-HW's
  keyhole: area 20.208 / 20.206 mm², max 0.037 mm (the blends). 3220.365 → 3415.089 mm³ (round 3: **3411.871**, 9.587 g).
- All sketches of both halves fully defined (`sketch_define`, nothing moved, volume unchanged by it).
- inventory_diff (both): Fillet4, Fillet6, Chamfer3 gone; Chamfer4 3 → 2 edges; concave R2.0 / R2.1 / R2.5 and convex
  R3.0 / R20 faces gone: all from the three deleted Run 1 features (decision 2).
- flat_mill_check along z: **0 FAIL** (was 1: the spot face). WARNs are CAD-D3's (four R1.05 generator corners, K R0.6).
  Every new internal corner is ≥ R1.1.

## 3. New parts (TRIG-HW 8.3), Components

| Part | Model | Volume (mm³) | Material |
|---|---|---|---|
| StopPin2x24 (×4) | Ø2 × 24, chamfers 0.2, axis part Y | 75.164 | Alloy Steel |
| SafetyStopBolt | Ø4 × 32, end chamfers 0.3, V-grooves 90° × 0.3 at **2.25 / 5.25** from the +y end (decision 4), groove Ø2.60 from 17.2 to 23.05 with 30° flanks and R0.3 roots (round 3: shoulders moved outside the span, §6) | 364.632 (round 3: 353.387; **round 4: 25.0 long, flush, Safe groove gone: 267.050**, §8) | Alloy Steel |
| EccentricBush (×2) | Ø6.50 × 7.00, bore Ø4.000 offset 0.200, rim notches 1.0 × 0.8 at ±90° from the offset | 138.093 | 7075-T6 |
| TriggerPlunger | Ø2.80 × **6.50** (decision 3), 0.1 edge breaks | 39.938 | Alloy Steel |
| TriggerSpring | simple solid, tube De 3.80 / Di 2.40 × 24.66 (installed at rest) | 168.114 | Alloy Steel |
| SearSpring | simple solid: coil Di 3.0 / De 5.4 × 4.8, legs 1.2 square: S1 6.88 at −18.59°, S2 8.5 at 182.99° (decision 11; round 3: legs from r 1.5, S1 to 6.42, §6) | 94.639 (round 3: 89.775) | Alloy Steel |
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

Round 3 replaced Tangent2 by Angle4 and Lock7/Lock8 by concentric + coincident + angle mates (§6).

## 5. PX2 in round 1 (not saved; superseded by section 6)

- Preload: only the trigger group moved, 4.1e-7 m. Every other component: 0.
- Load: the flexible A. Slider instance kept the bushes at their first insertion orientation (offset straight to the
  rear, before I corrected it to the radial); Lock keeps the instance's own relative pose. The bolt therefore sat 0.014 low
  and Tangent2 took its mirror root: trigger group at −1.12° instead of 1.5346°. An attempt to set the poses in Load moved
  the whole assembly 0.19 mm and flipped two sliders; it was discarded (close without saving).
- Reopening PX2 then hung SolidWorks (one core at 100 %, not responding, more than 13 min). Stopped (lock §6).

## 6. Round 3: deterministic mates, PX2, corrections

**A. Slider** (opened alone, every solve under 0.5 s; positions of all 74 components unchanged to 5.7e-9 m):
- **Angle4 restored**: TriggerLeft Front Plane to A. Slider Front Plane, 1.53458° (the pose's own angle), Tangent2 deleted.
  The slot's rest cap touches the bolt at 0.000° by construction (sweep below: no overlap at 0°).
- **Lock7/Lock8 replaced** on each bush by Concentric (Ø6.5 in the plate's bush hole), Coincident (outer end face on the
  plate's outer face, |y| 12.5) and an angle mate: the bush's Right Plane (its normal runs along the bore offset) at
  atan(0.500 / 7.010) = **4.0798°** to A. Slider's Front Plane, i.e. offset on the radial from the trigger pivot, β 0
  (Angle15 / Angle16). A first try with the bush's Front Plane (normal along its axis) was over-defined and removed.
- 129 mates, 0 errors, 0 suppressed (the "TriggerInitial" entry is an empty Run 1 folder). EccentricBush-1 and the bolt
  read under-defined: the round bolt turns freely about its axis.

**PX2** opened in 18 s, saved twice (after the open, after the part edits). Positions against the pre-task snapshot,
every component, Load and Preload: only TriggerLeft-1, TriggerRight-1 and TriggerReleaseBlock-1 moved, **4.08e-7**
(transform entries), from the 1.53458° rest; TriggerSpringSupport-1 removed (round 1). The new parts sit relative to
OutPlateV2-1 exactly as in A. Slider (≤ 1e-7) in both configurations. What's Wrong: the strings and MirrorA. Cam entries
CAD-FIX recorded before this task, nothing new.

**Corrections found by the sweep** (each part saved, `inventory_diff` lines explained, STEP after the last save):

| Part | Was | Now | Volume (mm³, from CAD) |
|---|---|---|---|
| SafetyStopBolt Sketch1 | 30°-to-axis shoulders *inside* 17.2–23.05: clean Ø2.6 only 18.41–21.84, so TriggerRight hit the shoulders from 5° of pull (0.01–0.80 mm³) | root Ø2.60 from **17.2 to 23.05** (TRIG-HW span), shoulders 30° from the radial face (0.404 long) outside it; clean Ø2.6 after the R0.3 roots 17.37–22.88 vs TriggerRight's band 17.5–22.75 in Fire (0.13 each side). D10/D11 150° → 120°, D21 8.95, D20 re-attached to the root start (14.8 from the −y end) | 364.632 → **353.387** |
| SearSpring Sketch2/Sketch4 | legs drawn from the coil axis: through pin D (2 × 1.348 mm³) and the bore; S1's top corner 0.335 into the sear flank (0.151) | legs start at r 1.5 (the coil bore); S1 1.5–**6.42** at −18.59° (its corner on the CAD flank, angle unchanged), S2 1.5–8.5 at 182.99°; legs redrawn and `sketch_define`d. inventory_diff: plane faces 18 → 10 (legs no longer cut the bore) | 94.639 → **89.775** |
| TriggerLeft ChannelSketch (TriggerRight follows) | R1.1 seat corners: the spring's square end met them 0.77 before the seat (4 × 0.176 mm³) | walls run to the seat plane (t 31.16 unchanged), **two R0.6 reliefs past the seat** at the corners, flat seat 1.5 (`D15`) between them; inventory_diff: concave R1.1 faces 11 → 9 (the two corners). flat_mill_check z: 0 FAIL, the two R0.6 reliefs are WARN (Ø1.2 or smaller mill, decision 15) | TriggerLeft 3531.644 → **3528.426**; TriggerRight 3415.089 → **3411.871** |

## 7. Interference over the motion (PX2 Load)

Each latch group turned about its own pivot pin axis (trigger B(−215.8867, 6.0), sear (−195.4327, 9.5901), nut
(−185.9867, 16.0)); a twin angle is +rotation about +y here (checked: +2° lifts the slot off the bolt, −2° drives it in).
Each step is checked against every part whose box meets the swept box (35 parts for the trigger, 20 sear, 15 nut),
coincident faces not counted; transforms restored exactly (difference 0). Latch part on latch part is the designed contact
(CAD-D4's rule).

| Sweep | Result after round 3 |
|---|---|
| Trigger −1.6, 0, 2.5 … 17.5, 20.51, 22.3° | clean, except designed: slot on the bolt only past the rest stop (−1.6°: 2.41 mm³) and past the overtravel stop (contact 0.0007 at **20.51°**, 2.23 at 22.3°); the plunger riding back on the bolt (simple solid locked to the trigger, 0.30 → 10.9 mm³) |
| Sear 2.03 … −34.7° (9 steps) | clean, except designed: the sear touches its stop pin at 2.03° and −34.7° (0.0003–0.0007 mm³); the lobe pushes spring leg S1 as the sear opens (simple solid at the latch pose) |
| Nut −4.6 … 51.6° (9 steps) | clean (0.0002–0.0004 mm³ on its own pivot pin: numerical) |
| Catch (−4.6 / 2.03 / 0) and release (51.6 / −34.7 / 22.3) | no latch part in another; the same designed contacts |
| Safe (bolt 3.0 toward −y) | trigger free to 0.8°, TriggerRight's pocket meets the bolt between 0.8 and 0.9° (TRIG-HW: 0.80°) |
| New parts at rest vs everything | detent wire on the bolt 0.10 mm³ (designed preload in the V-groove); **bolt vs PlateArm / PlateArm_ M** |

**Open: the bolt ends under the cocking lever.** The lever's crank plates PlateArm-1 / PlateArm_ M-1 lie 0.1 outside the
frame plates (|y| 12.6–16.9) and carry an R5.0 boss about the lever pivot B(−229.887, 6.0). The bolt centre is 6.81 from
that pivot (near edge 4.81), and its ends stand out to y 17.5 / −14.5 (Fire) or 14.5 / −17.5 (Safe). Overlap 5.660 and
2.332 mm³, the same in Load and Preload (the crank is at the same angle in both). The boss alone covers 0.19 of the bolt
at every lever angle, so no lever position frees it. Neither TRIG-HW's clearance list nor CAD-D4 checked these plates.
Options and recommendation: `docs/handoffs/CAD-D5.md`.

Pre-existing, not this task: Tensioner vs M4x12 Countersunk ×2 (32.31 mm³), vs MidPlateV2 ×2 (4.06), vs the risers (0.31);
PlateArm_ M vs 3x33 Dowel (7.56); TriggerLeft vs the M3x6 / M3x4 modelled threads (8.10 / 7.02, CAD-D3).

STEP (after the last save): `OneDrive\PX2\STEP\` SliderBody_OutPlateV2, MirrorSliderBody_OutPlateV2, SliderBody_MidPlate2,
SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2, IgliCoating, TriggerLeft, TriggerRight, SafetyStopBolt, EccentricBush,
StopPin2x24, TriggerPlunger, TriggerSpring, SearSpring, DetentWire.

## 8. Round 4: bolt 25.0 flush, fixed stop only (Gabriel 12-04 09:00, option (a)); Lock mates replaced

Start: SolidWorks had no dialogs; PX2 was open with about 100 documents flagged dirty. PX2 Load positions equalled round
3's saved snapshot for all 234 components. The flags were load-time flags and were not saved (handoff decision 20).

**SafetyStopBolt, Sketch1 (Revolve-Bolt), edited in place** (handoff decision 18). Profile, from the +y end (part X 0):

| Item | Was | Now |
|---|---|---|
| Length D6 | 32.0 (ends y +17.5 / −14.5 in Fire) | **25.0** (ends **y ±12.5**, flush with OutPlateV2 / mirror outer faces) |
| +y end | 0.3 chamfer, Safe V-groove at 2.25, Ø4 land | deleted (the Safe position no longer exists) |
| Fire V-groove (y 12.25, under the detent wire) | 5.25 from the end, 90° × 0.3 | **0.25 from the end** (D4), 0.3 deep (D7), 45° flanks (D8 135°). It runs out through the end face, which ends at r 1.95, and there is no end chamfer |
| Ø2.6 neck root | 17.2–23.05 from the +y end | 12.2–18.05 (D20 12.8, D21 6.95 from the −y end): **same world y +0.3 … −5.55** |
| −y end | 0.3 chamfer at 32 | 0.3 chamfer at 25 |
| Neck depth | D4 0.7 to a deleted line | D9 0.7 to the Ø4 line |
| Description | 32.0, Safe/red band | 25.0, fixed stop, Gabriel's decision quoted |

- Volume from CAD: 353.387 → **267.050 mm³**; mass 2.721 → **2.056 g** (Alloy Steel); one body; Groove roots R0.3 still
  on its 2 edges; sketch fully defined.
- `inventory_diff` lines, all from the removed 7 mm:
  - cone faces 8 → 5: the +y chamfer and the two Safe-groove flanks;
  - cylinder faces 5 → 3: the Ø4 lands on the +y side of the Fire groove;
  - convex R2.000 faces 4 → 2.
- `flat_mill_check` is not applicable: a turned steel part.

**A. Slider** (every solve under 0.5 s; components compared with the start of round 4):
- The bolt's axial mate: Distance12 (+y end 5.0 out of OutPlateV2-1's outer face) is replaced by **Coincident139**,
  end face on that face, aligned. The bolt moved **5.000 mm along y only**.
  - A first try with the anti-aligned option flipped the bolt end for end. It was deleted and the pose restored.
- **Lock3–Lock6 replaced** (handoff decision 19). After the A. Slider save, PX2's rebuild moved the four Lock-mated parts
  0.23 m (Load). Restoring their poses did not hold through a rebuild. New mates:

| Part | Mates (all to structural parts) |
|---|---|
| SearSpring-1 | Distance55–57: its planes 27.8867 / 12.5 / 12.0 from OutPlateV2-1's planes |
| DetentWire-1 | Distance73–75: 17.8867 / 0.25 / 8.35 from OutPlateV2-1's planes |
| TriggerPlunger-1 | Coincident150 (mid-plane on TriggerLeft's inner face, y 0), Distance32 (1.45 to the 2.9-channel wall), Distance33 (tip 31.16 from the spring seat face) |
| TriggerSpring-1 | Coincident153 (y 0), Distance38 (1.95 to the 3.9-channel wall), Distance39 (front end 24.66 from the seat face) |

- One script error left five duplicate plunger mates in error. They were deleted before the final set, and the count was
  checked: **137 mates, 0 errors, 0 suppressed, no Lock**.
- Constraint status: the bolt and EccentricBush-1 are under-defined (the bolt spins freely about its axis, as in round
  3); the rest are fully defined. Every other component unchanged (< 1e-8).

**PX2** (kept open, not reopened; `EditRebuild3` only):
- Load vs the start of round 4, and Preload vs round 3's final snapshot: only SafetyStopBolt-1 moved, **5.000 mm along
  y** (intended).
  - Plunger and spring: 4.07e-7. They now follow TriggerLeft's known 4.08e-7 rest offset (round 3).
  - Sear spring and detent wire: 6e-9.
  - Everything outside the trigger: 0.
- What's Wrong: MirrorA. Cam-3, LoadPrimaryString and LoadSecondaryString, all recorded by CAD-FIX before this task.
- Saved.

**Interference (PX2, coincident faces not counted; transforms restored to a difference ≤ 2e-16):**

| Check | Result |
|---|---|
| Lever: A. Arm-1 turned about the lever pivot (its origin; its rotation is the crank α, 7.013° at stow) to α 7.0 … 139.7° (15 poses), Load and Preload: bolt, EccentricBush-1/-2, DetentWire vs PlateArm-1 / PlateArm_ M-1 | **none** |
| Bolt vs PlateArm / PlateArm_ M / ArmSpacer from −135° to +135° about stow (23 poses), Load and Preload | none |
| Bolt at rest vs its 19 neighbours (handles, limbs, plates, trigger, bushes, plunger, wire) | only DetentWire 0.1006 mm³ (designed preload) |
| Trigger −1.6 … 22.3° (bolt vs TriggerLeft, TriggerRight, ReleaseBlock, plunger, spring) | −1.6°: 2.412 (past the rest stop); 20.51°: 0.0007 and 22.3°: 2.230 (overtravel stop); plunger simple solid 0.30 → 10.885; TriggerRight 0 throughout. Same as round 3 |
| Sear and nut sweeps | not re-run: the bolt does not reach them, and SearSpring / DetentWire are in their round-3 poses (6e-9) |
| Sanity | with coincident faces counted, the bolt–bush and plate–spacer contacts are found |

**Axial play to the lever** (bolt shifted along its axis, PlateArm / PlateArm_ M):

| Lever | +y (PlateArm) | −y (PlateArm_ M) |
|---|---|---|
| Stowed | 0 at 0.3, 0.0106 at 0.5, 0.295 at 1.0 | 0 at 0.5, 0.382 at 1.0 |
| Open 10° | 0.024 at 1.0 | – |
| Open 30–132.7° (boss only) | 0.0001 at 1.0, 0.285 at 3.0 | – |

At stow the plate material over the bolt starts at |y| 12.73 (the edge break), not at the 12.6 face. Round 3's overlaps
are reproduced with the bolt at its old position: −2 mm gives 2.3323 mm³ against round 3's 2.332.

**Note on frames (measured):** in PX2, `GetBox` and the top-level A. Arm-1 transform are in the top frame (frame B
− 231.724 mm in x). Nested A. Slider components' `Transform2` reads in frame B. A first trigger sweep that mixed the two
was discarded.

STEP: `OneDrive\PX2\STEP\SafetyStopBolt.step` re-exported after its last save (41.9 kB). The other 14 STEP files are
round 3's; those parts did not change in round 4.
