# CAD-B change log: limb root crown (R 40) and tip clamp (blind slot, 7075, wall 3.0) — 2026-12-03

Backup before the first edit (made by the orchestrator): `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-B_run2.zip`
(17:31). Snapshot: `data/cad_snapshots/2026-12-03_CAD-B_limb_root_tip.json`. Decisions: `docs/handoffs/CAD-B.md`.
Requirements: `docs/handoffs/STR-08.md` §2–§4 and `docs/handoffs/AS-SIZE.md` §3.4. Frame B, mm, deg. Every value below
is `from CAD` (SolidWorks 33.5, nominal, read back after saving) unless marked otherwise. No file was renamed or deleted.
Each part was saved after its feature rebuilt with zero errors. Every sketch created or edited is fully defined.

## Per part

| Part | Feature | Change |
|---|---|---|
| CylLimbRetainerStock (master of Top/BottomCylLimbRetainer) | Sketch4 `D1` | crown **R 100 → R 40**. The apex stays the sketch point on the Ø9.7 post circle (`D1@Sketch2` 4.85, coincident with `Line2` through the post axis, normal to the limb), so the crown centre lies on that line and the 0.35 overlap at the apex is unchanged. Fully defined |
| same | Fillet2 | R 1.0 end blends unchanged. With R 40 the blend tangents sit ±4.658 from the apex, 0.272 below it; front tangent angle **6.69°** (STR-08 nominal ±4.687 / 0.2755 / 6.73°) |
| same | Sketch2 `D4` | post and crown length **22.5 → 30.1** (Boss-Extrude1 runs up to the post top). The crown now spans z_B 29.9–60.0 (upper limbs) and 16.9 to −13.2 (lower); the limb is 30.0–60.0 / −13.2–16.8 |
| same | **CrownEndBreak** (new fillet, R 0.5) | edge break on the crown's outer end: crown, both R 1 blends and the side lines (tangent chain). The inner end has no free edge: it runs into the existing R 2.6 floor fillet |
| same | volume | 3933.398 → 4572.182 mm³ (Top 3161.084 → 3644.604, Bottom 3548.937 → 4082.428). Top keeps its Ø8.85 × 5 counterbore at the post's outer end; both derived parts rebuild with no error |
| LimbClampSpacer | Sketch1 `D2`, `D4` | thickness **5.0 → 5.10**, limb seat Ø 5.0 → **5.10** (same radius as the slot end). 619.761 → 628.235 mm³. MirrorLimbClampSpacer follows |
| LimbClamp | Sketch1 | slot `D2` **5.0 → 5.10**. The shared wall offset (old D3 2.0, both walls) is replaced by two wall dimensions: **tension wall `D3` 3.0** (axle/tab side, +m) and **compression wall `D7` 2.0**. `D6` 3.0 → 1.95, so the tab's outer face (and the axle half-bore, m 7.75) does not move. Deleted: the offset relations and the construction arcs/line (Arc5, Arc8, Line17) that tied the tension wall to the compression-side radius. Added: Line4 vertical, Line4–Line8 and Line5–Line13 collinear, Arc4 and Arc3 concentric with the slot arcs, Arc4 tangent to Line5, the wall corner level with the slot-end centre. Fully defined. `D1` 30 (seat to seat) is unchanged, so the closed end's outer face stays at w −17.0 (0.4 mm cam gap unchanged) |
| same | Cut-Extrude1 `D1` | axle half-bore depth **10 → 8**: it now ends at the tab's end face (w −9). At 10 it would have notched the thicker wall over w −9…−7 to 2.18 mm. The 6X25 axle ends at w −9.1 |
| same | **EndWallSketch** + **EndWall** (new, boss 3.0) | blind slot / positive axial stop (STR-08 T3): the slot's own stadium (5.10 × 30.0, R 2.55 ends) at a 0…−3. The limb's end face bears on its floor at a −3.0 (147.4 mm² face). Equations tie the sketch to Sketch1 (`D1` = slot width, `D2` = D1 − D2, `D3` = (D1 − D2)/2) |
| same | **ExitEdgeR1.5** (new fillet) | R 1.5 on the slot's exit edges (a −20): both walls and the closed slot end, the full slot length. On the 2.0 compression wall the round runs into the outer 0.5 chamfer (full round-over, as STR-08 T5 allows) |
| same | configuration **Lower** (new) | for the lower limbs: EndWall and ExitEdgeR1.5 suppressed, **EndWallLower** (same sketch, start offset 17) and **ExitEdgeR1.5Lower** at the other end. The base part is symmetric along a, so this is exactly the opposite hand of Default. See decision 6 |
| same | material | 6061-T6 → **7075-T6 (SN)** (both configurations). 3548.015 → 4542.335 mm³, 12.76 g |
| MirrorLimbClamp | (derived) | follows Default; material 7075-T6 (SN). 4542.267 mm³ |
| `SDSliderTest\MirrorLimbClamp1.SLDPRT` | **new file, written by SolidWorks** | PX2's MirrorComponent1 created this opposite-hand copy of LimbClamp when A. Cam's lower clamp went to "Lower" (the folder SolidWorks uses for its mirror parts). Used at the lower right in configuration Lower; 7075-T6 |
| 25mm Limb, 25mm Limb Preload | Sketch1 `D5` | tip straight **50.0 → 47.0** (STR-08 T4). Strip 290 → 287. Volume −433.905 mm³ each (41921.127 → 41487.222 and 41921.766 → 41487.850). Exit face, axle bore and free length do not move |

Not drawn (STR-08 T4 detail): the 0.5 × 45° break on the limb's end-face edges. The limb is a swept stadium with no
separate end feature; the break is a shop note for the strip, listed in the handoff.

## Assemblies

| Assembly | Change |
|---|---|
| A. Cam | M4x12-1 replaced by **M4x18** (its pattern and mirror instances follow, 4 screws). Stack 3.0 + 5.10 + 2.0 = 10.1 + washer + nut. **LimbClamp-2** (MirrorComponent1 instance, lower limb) set to configuration **Lower**. Zero errors |
| PX2 Load | **Coincident17**: Limb-1 tip end face ↔ LimbClamp-1 **slot floor** (EndWall face), anti-aligned (was the clamp's a = 0 end face). **Parallel2**: its clamp face (the tab's top face, absorbed by the R 3 Fillet1 when the wall grew) is replaced by LimbClamp-2's slot face; nothing moved (≤ 4e-12). A. Cam-1/LimbClamp-2 set to Lower in Load too (A. Cam is flexible there and PX2 keeps the nested configuration) |
| PX2 Preload | **Coincident18** rebuilt as Load's construction: Limb Preload-1 tip end face ↔ LimbClamp-1 slot floor, anti-aligned. It used an edge of Limb Preload-3 on LimbClamp-2's old end face; that face was lost when the end wall merged, and re-pointing to the floor moved the cam 14 mm, because the edge belongs to another limb |
| MirrorA. Cam | regenerated by PX2's MirrorComponent1 after the A. Cam change: new mate set (Gabriel's six broken concentric mates are gone); **two over-defined warnings** remain, Coincident20 (MirrorLeftCam ↔ MirrorA. Cam plane) and Distance4 (MirrorLeftCam ↔ MirrorExtLimbClamp-1). Lower right = MirrorLimbClamp1-3, configuration Lower. The right cam's pose is unchanged (below). The opposite-hand wall screws are still `MirrorM4x12` (12 long): Gabriel's MirrorComponent1 repair (DESIGN_LOCK §6) re-creates them from M4x18 |
| A. Riser | rebuilt and saved: M5x50 follows the counterbore (head z 55.0–60.0, tip z 4.6). Zero errors |

## Positions (nothing moved that should not)

| | Load (full draw) | Preload (brace) |
|---|---|---|
| Cam axle, left / right | B(−65.0865, ±84.9630), z **23.3172** (CAD-A2: 23.279) | B(−70.5048, ±125.4277), z **23.3499** (CAD-A2: 23.400) |
| Right cam φ (mirrored reading, as CAD-A2) | 174.60854° | 278.74137° |
| LimbClamp-1 origin | B(−55.844, 76.3237), unchanged in a and m | B(−59.2872, 119.5773) |

The axle positions and φ are exactly CAD-A2's. The only shift is **along the axle (w)**: +0.038 mm in Load and
−0.050 mm in Preload. It comes from the 5.10 slot's seats: the seat radius grew 0.05 and the seat-to-seat length stayed
30.0. Negligible against the cam groove.

## Interference after the change (mm³)

| Pair | Load | Preload | Reading |
|---|---|---|---|
| Retainer crown × limb (each of 4) | 176.6 / 178.5 | 94.4 | the intended 0.35 crown squeeze, now over the full 30 mm width (CAD-A2: 154–157 / 90) |
| LimbCushion × limb | 17.7 | – | the intended 0.50 TPU squeeze, unchanged |
| LimbClamp × limb, UL / LL / UR / LR | 0 / 5.1 / 20.6 / 27.0 | – / 2.7 / 23.2 / 27.1 | the known slot-end seat overlap and 0.1 mm left/right offset (CAD-09 §1; CAD-A2: LL 12.1, right 53 / 64). The end walls do not touch the limbs |
| M5x50 head × limb | 0.9 | – | was 1.5 (CAD-A2) |
| M5x50 × BottomCylLimbRetainer | 40.1 | – | thread in the Ø4.2 tapped hole (modelled at drill size), as before; engagement now 17.6 mm (was 25.2) |
| M4x18 × M4 nut / washer, M3x8 × clamp tab | 10.4 / 3.0, 4.4 | – | threads modelled at minor/drill size, as before |

## Rebuild state

- Parts edited: zero errors, every edited or created sketch fully defined (Sketch4, Sketch2 of the retainer stock;
  Sketch1 and EndWallSketch of LimbClamp; Sketch1 of LimbClampSpacer; Sketch1 of both limbs).
- A. Cam, A. Riser: zero errors. MirrorA. Cam: two over-defined warnings (above); before this task it had six broken mates.
- PX2: MirrorA. Cam-3 warning (as before); the four string parts' errors and warnings are CAD-A3's (as before). PX2 saved
  with Load active.
- Not saved, not mine: TriggerLeft/Right, TriggerReleaseBlock, TriggerBlockDowel, A. Slider, A. Arm. They were already
  flagged as modified when this session started (left in memory by CAD-D3's session; CAD-D3 saved its own work).

## Corners

The new end wall's profile is the slot's stadium. Its convex end is tangent to the walls, so it adds no internal
corner seen along the tool axis (a). The floor-to-wall edges are square (STR-08 T3: square end mill). LimbClamp is
not a plate part, so DESIGN_LOCK §6's corner rule was not applied blindly. Nothing else was edited.
