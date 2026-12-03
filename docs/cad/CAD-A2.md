# CAD-A2 change log: limbs at 30 × 5 in the pick's poses (2026-12-03)

Backups (`OneDrive\PX2\_backups\`): `PX2_backup_2026-12-03_CAD-A2_run2.zip` does NOT hold the pre-CAD-A2 state. It was
rewritten at 16:06 by the round-2 start and then held the state after round 1; that copy is kept as
`PX2_backup_2026-12-03_CAD-A2_run2_round2-start.zip` (16:06:06). The round-3 start wrote the same name again at
16:19:40. That zip holds the state after round 2, unchanged since the last save at 16:12. The pre-CAD-A2 state is
`PX2_backup_2026-12-03_CAD-A_run2.zip` (13:31) plus CAD-A's recorded edits (`docs/cad/CAD-A.md`), or OneDrive
version history. Later rounds' zips are named `_roundN` and do not overwrite these. Snapshot:
`data/cad_snapshots/2026-12-03_CAD-A2_limbs.json`. Limb shape: `docs/cad/CAD-A2/limb_arcs.py` → `limb_arcs.json`.
Decisions: `docs/handoffs/CAD-A2.md`.

Frame B, mm, deg. Geometry is `from CAD` (SolidWorks 33.5, nominal), read after closing and reopening PX2 from disk.
The limb shapes are fitted to the twin's solved elastica of `str03_pick_camD_30x5` (`simulated`). The Preload world of
PX2 is frame B shifted by −231.7238 in x (the whole assembly, A. Riser included, as before this task); Preload numbers
below have that shift removed. No file was renamed or deleted. Each part was saved after its feature rebuilt with
zero errors.

## Result

| | Load (full draw) | Preload (brace) |
|---|---|---|
| Cam axle from the CAD | B(−65.0865, 84.9630), z 23.279 | B(−70.5048, 125.4277), z 23.400 |
| STR-03 pick (`build_pick_metrics.json`, simulated) | B(−65.0811, 84.9657) | B(−70.5015, 125.4347) |
| Axle error | **0.006 mm** | **0.008 mm** |
| Cam φ from the CAD / pick | 174.60854 / 174.60854° | 278.74137 / 278.74137° |
| Right cam (MirrorLeftCam-1) from the CAD | B(−65.0865, −84.9630), φ 174.60854° (mirrored) | B(−70.5048, −125.4277), φ 278.74137° (mirrored) |
| Before this task | B(−69.259, 47.317), φ 79.92° | B(−68.255, 115.511), φ 227.92° |
| Limb centres z_B | 45.00 (upper), 1.80 (lower) | same |

The right cam is the exact mirror of the left one about y 0 in both configurations (rotation matrix within 3.5e-6 in
Load and 8e-13 in Preload, axle 0.0000 mm), measured after reopening PX2 from disk. φ of the right cam is read as the
left cam's φ after the mirror: atan2(−R01, R00).

**Tolerance:** the drawn centreline lies within 0.030 mm (full draw) and 0.023 mm (brace) of the twin's elastica.
The cam axle is within 0.01 mm of the pick and φ within 0.0001°. Most of the axle error is the rounding of the
dimensions: the arcs alone give 0.007 / 0.002 mm. The rest is the CAD tip clamp's axle offset against the twin's
(40, 7.76).

Limb inner faces stay at z_B 30.00 / 16.80; the limbs grew outward only (30.0–60.0 and −13.2–16.8). The cam axle
height did not move (Load z 23.279, Preload 23.400, both as before).

## Per part

| Part | Feature | Change |
|---|---|---|
| 25mm Limb (Load) | Sketch1 (sweep path) | Root straight Line3 58.0 (D3) and tip straight Line5 50.0 (D5) kept. The single arc Arc4 R260.6958 / 40° (with its path-length dim D2 290) is replaced by **4 tangent arcs**: R 340.1 / 429.1 / 656.0 (D2, D7, D9) / 1401.89 (driven), arc lengths 42.43 / 54.66 / 51.11 / 33.80 (D6, D8, D10, D11; sum 182.00, so the strip stays 290.0 long). Tip angle D4 40° → **20.292°**. Fully defined. |
| 25mm Limb | Sketch3 (section) | D2 20 → **25**: stadium **30.0 × 5.0** (25 flat + 2 × R2.5), still symmetric on the path |
| 25mm Limb | volume | 34674.905 → 41921.127 mm³ |
| 25mm Limb Preload (brace) | Sketch1 | Arc4 R1042.783 / 10° → 4 tangent arcs R 1350.4 / 1795.9 / 2815.4 / 5938.93 (driven), lengths 37.41 / 54.38 / 53.77 / 36.44, D4 10° → **4.768°**. Fully defined. |
| 25mm Limb Preload | Sketch3 | D2 20 → 25 (30 × 5). Volume 34675.802 → 41921.766 mm³ |
| LimbClamp | Sketch1 | slot D1 **25 → 30**. Sketch unchanged otherwise. Two tangencies were added (Arc1–Line2, Arc1–Line3: the slot sides on the seat arc, 0.07 µm off tangent after the change), plus one added by `sketch_define` (Arc5–Line4, construction). Fully defined, no over-defining relation. Volume 3150.513 → 3548.015 mm³ |
| MirrorLimbClamp | (derived) | follows: 3548.015 mm³ |
| RearLimbHolder | Sketch1 | bearing flat D2 **22.5 → 27.5** (inner edge kept by D1 6.65 from the mirror plane). Boss-Extrude2 and Mirror1 follow; z ±29.17 → ±34.17. Volume 8517.789 → 10087.771 mm³ |
| LimbClampSpacer | – | part unchanged; moves 5.0 outward with the clamp face it is flush with (A. Cam `Coincident12`) |

The LimbClamp slot is symmetric about the part origin, so D1 30 grows it 2.5 on each side in the part. The clamp's
place in A. Cam comes from its M3 tab holes (`Concentric3` to ExtLimbClamp), and those holes are tied to the inner
seat. So in A. Cam the clamp moves 2.5 outward and the inner seat stays at the same A. Cam z (6.6). The outer seat,
the wall tops and the two M4 holes move 5.0 outward.

## Assemblies

| Assembly | Change |
|---|---|
| A. Riser | `Coincident29` (Load) and `Coincident17` (Preload) held the limb's width position with a seam edge that no longer exists at 30 mm. Each is replaced by a **tangent mate between the RiserLeft face (world z 30.0) and the limb's inner R2.5 edge on the root straight**: `LimbInnerEdge_Load`, `LimbInnerEdge_Preload`. Both mirrored limbs follow through MirrorComponent1/2. Zero errors in both configurations |
| A. Cam | no mate edited. LimbClamp-1/-2 move 2.5 outward, LimbClampSpacer-1/-2 and the M4 × 12 stacks 5.0 outward (patterns follow). LeftCam, axle, ExtLimbClamp and M3 screws unmoved. Zero errors |
| MirrorA. Cam | the -1 set follows its mates. The fixed, unmated -2 set (MirrorLimbClamp-2, MirrorLimbClampSpacer-2) and the M4 stacks were moved by the same amounts along the axle, by transform. MirrorLeftCam-1 turned about its axle from 42.921° to **88.509°** (the same angle as LeftCam-1 in A. Cam), by transform: MirrorA. Cam-3 is rigid in PX2 Preload, so this saved angle is the right cam's brace angle (handoff decision 9). The six broken Concentric mates are the pre-existing ones (Gabriel's own MirrorComponent1 repair) |
| PX2 Load | `Angle1` (cam face to the Limb-1 tip face) 33.0° → **41.979387°**, dimension flipped |
| PX2 Preload | `Parallel4` (cam face parallel to an assembly plane, which cannot give φ 278.74°) replaced by **`AnglePreloadCam`**: angle between the same cam face and the 25mm Limb Preload-1 tip face, **130.588214°**. This is the same construction as Load's Angle1 |

The A. Cam pose on the limb tip is unchanged in principle. Load: `Concentric19` (spacer seat on the outer edge),
`Coincident17` (end face), `Parallel2`. Preload: `Concentric10` (clamp seat on the inner edge), `Coincident18`.

## Nothing else moved (acceptance line 4)

All 202 resolved components were compared in each configuration, before and after (transforms, tolerance 1e-4 mm and
1e-7). Relative to A. Riser, A. Slider, A. Arm and A. Handles moved by 0.0000 in both configurations. What moved:

- the 4 limbs of the configuration, 2.5 outward along z;
- A. Cam-1 and MirrorA. Cam-3 as rigid bodies (the pose): Load (4.17, ∓37.65) mm and 0.33 rad, Preload (−2.25, ∓9.92) and 0.09 rad;
- inside them: LeftCam turned (Angle mates) and MirrorLeftCam with it (Load: flexible, it follows; Preload: its saved
  angle in MirrorA. Cam, 0.706 rotation-matrix change, same as LeftCam), the clamps ±2.5, and the spacers and M4
  stacks ±5.0, all along the axle.
- A. Arm and A. Slider were re-saved (rebuild flag only); their components moved 0.0000.

One more change shows only in Preload: **MirrorM3x8 Countersunk-1…4 sit 8.0 mm along their own axis from where
PX2 Preload showed them before**, and MirrorM4x12-1…4 16.0 mm. This task did not move them. They are the
opposite-hand fastener copies of MirrorA. Cam. In that file they were already saved at those positions: the fixed
ones too, which no rebuild can move. MirrorA. Cam-3 is rigid in PX2 Preload, so a rebuild there shows the file's
positions. In Load it is flexible and they sit as mirrors of the source. PX2 Preload simply had not been rebuilt since.
Gabriel's own MirrorComponent1 repair (DESIGN_LOCK §6: untick "create opposite hand" for the fasteners) re-creates
these copies.

## Interference after the change (volumes, mm³)

| Pair | Load | Preload | Reading |
|---|---|---|---|
| Retainer crown × limb | 154–157 | 90 | the intended 0.35 mm crown squeeze (DESIGN_LOCK §2), now on a straight root. The drawn curved root gave 180–185 (CAD-09) |
| LimbCushion × limb | 17.7 | 30.8 | the intended 0.50 mm TPU squeeze |
| RearLimbHolder × limb | 1.4 | 1.4 | the known 0.05 mm channel-edge offset (CAD-09) |
| LimbClamp-2 × Limb-2 | 12.1 | – | the known 0.1213 mm slot-end overlap (CAD-09 §1b) |
| MirrorLimbClamp-1/-2 × right limbs | 53 / 64 | 55 |
| Right cam (MirrorLeftCam-1) × anything | – | 0 (left cam: 35.9 with PreloadPrimaryString only, the old-pose string, CAD-A3) | about 0.1 mm deep over the clamp face: the riser's right side is mirrored about y −0.05 and the cams about y 0 (CAD-09 §1, clamp points y +72.7404 / −72.8404), and the slot has no clearance (CAD-B makes it 5.10) |
| M5x50-1/-2 head × Limb-1/-3 | 1.5 | – | z 47.4–52.4, inside the old 25 mm width. The old drawn root curved deeper there (sag at the retainer axis 0.43 vs 0.33 mm now), so the widening did not cause it. Listed for CAD-B (crown) |
| MirrorM3x8 Countersunk × right Preload limbs | – | 31.8 each | the opposite-hand copies above |

Nothing outward of the 30 mm limbs touches them (anchor_envelope §4: no part within 15 mm).

## Rebuild state

- Parts edited (25mm Limb, 25mm Limb Preload, LimbClamp, MirrorLimbClamp, RearLimbHolder): zero errors, no
  under-defined sketch.
- A. Riser (Load, Preload), A. Cam: zero errors.
- MirrorA. Cam: Concentric1, 2, 4, 5, 6, 7 broken, as before (Gabriel's).
- PX2: MirrorA. Cam-3 warning, as before. LoadPrimaryString / PreloadPrimaryString show an **error** and the two
  secondary strings a warning. Their in-context sketches follow the old cam and limb pose. CAD-A3 redraws them on
  these poses (CAD-A's audit: "CAD-A3 has to clear them"). PX2 is saved with Load active, as it was.

## Not done here (listed)

- Retainer crown width (STR-03 L5, first half): left to CAD-B. See handoff decision 3.
- STR-03 L4 (M4 × 12 → M4 × 16/18): not needed for the width. See handoff decision 4.
- L6 LimbCushion: fits as drawn (STR-03); its 9.9 mm band is now off-centre on the 30 mm limb, as STR-03 says.
- Corners: none edited. The LimbClamp slot end is a full R2.5 and the RearLimbHolder channel edge is R2.5, as
  before. The longer walls and flat add no new internal corner.
- The twin's preset still has `z_centres_B` 42.5 / 4.3. The CAD now has 45.0 / 1.8 (STR-03 L1). No twin file was
  changed.
