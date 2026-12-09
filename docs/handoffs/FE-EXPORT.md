# FE-EXPORT handoff: every FE study on `px2_2026-12-07_final`, and the twin's FE coverage

**Outcome.** `builds.p2_pick` in `px2_twin/web/3d/meshes/index.json` now points at `px2_2026-12-07_final` (TWIN-EXP2
Decision 8: flipped in the same commit as the re-export). `python -m tools.fe export-all --mesh-set px2_2026-12-07_final`
maps every registered study (`manifest.json` + `manifest.d/*.json`) onto the complete CAD: 90 fields, all
with the final GLB's `glb_sha256`, a second run writes nothing (`0 exported`), and `tests/test_fe_export.py` checks
it for every manifest target without solving.

Labels: stresses are `simulated` (CalculiX C3D10 or the in-house station solver on `assumed` loads and supports as each
study states); vertex-to-FE distances, areas and shifts are `measured` from the meshes; no bench data exists.

## What changed per study

| Study | Parts | What FE-EXPORT did | max vertex-to-FE (mm) |
|---|---|---|---|
| FE-BOW | Tensioner, LimbClamp x4 | re-map; Tensioner `peak_to_nearest_vertex`; clamp + cam-group shift (`translate_B`) | 0.446 / 0.105 |
| FE-CAM | LeftCam x2 | cam-group shift (`translate_B`) | 0.855 |
| FE-KNOB | CableKnob x2, EccentricBush x2 | knob shift (`translate_B`); bush re-map (display mesh off, Decision 12) | 0.013 / 0.017 |
| FE-RISER | risers, retainers, holders | re-map (display mesh off, Decision 12) | 0.093 |
| FE-TRIG | TriggerLeft/Right, Sear, NutV2, ReleaseBlock | re-map (display mesh off, Decision 12) | 0.777 |
| FE-HANDLE | MidPlate2 x2, ArmSpacer | re-map | 0.126 |
| FE-COCK | OutPlateV2 x2, PlateSliderV3 x2 (new), PlateArm x2, PlateMidarmV2 x2 | carriage registered (twin vertices, Decision 12); `fe_node` on both midarms | 0.712 |
| FE-MOVE | MidPlateV2 x2 | re-solved on the final CAD (`0be9d9e03202f3f8`), stations `moving_midplate_v3`, `fe_node` peak | 0.161 |
| FE-LIMB | 25mm Limb x4 | re-map (beam field) | pose 0.647 |

## Coverage of the twin's structural parts

`yes` = a field in the twin (study, cases, display mesh or not). Fasteners, springs, strings and catalogue pins are
grouped at the end.

| Part | Study | Cases | Field on | max vertex-to-FE (mm) | Display-mesh note |
|---|---|---|---|---|---|
| MirrorLeftCam#1 | FE-CAM | 3 | twin vertices | 0.855 |  |
| MirrorLimbClamp#1 | FE-BOW | 1 | twin vertices | 0.092 | LimbClamp FE body 0 is LimbClamp.step (with the 3.0 TIP-PIN cross-pin hole) fused with LimbClampSpacer: +3.23  |
| MirrorLimbClamp1_Lower#1 | FE-BOW | 1 | twin vertices | 0.105 | LimbClamp FE body 0 is LimbClamp.step (with the 3.0 TIP-PIN cross-pin hole) fused with LimbClampSpacer: +3.23  |
| LeftCam#1 | FE-CAM | 3 | twin vertices | 0.655 |  |
| LimbClamp#1 | FE-BOW | 1 | twin vertices | 0.092 | LimbClamp FE body 0 is LimbClamp.step (with the 3.0 TIP-PIN cross-pin hole) fused with LimbClampSpacer: +3.23  |
| LimbClamp_Lower#1 | FE-BOW | 1 | twin vertices | 0.105 | LimbClamp FE body 0 is LimbClamp.step (with the 3.0 TIP-PIN cross-pin hole) fused with LimbClampSpacer: +3.23  |
| RiserLeft#1 | FE-RISER | 2 | twin vertices | 0.093 | twin GLB RiserLeft is not a closed solid: FE from the 12-05_b STEP assembly, twin-vertex field only |
| RiserRight#1 | FE-RISER | 2 | twin vertices | 0.093 | twin GLB RiserRight is not a closed solid: twin-vertex field only, the RiserLeft solve mirrored across y = -0. |
| TopCylLimbRetainer#1 | FE-RISER | 3 | twin vertices | 0.032 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| BottomCylLimbRetainer#1 | FE-RISER | 3 | twin vertices | 0.03 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| FrontLimbHolder#1 | FE-RISER | 3 | twin vertices | 0.034 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| RearLimbHolder#1 | FE-RISER | 3 | twin vertices | 0.063 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| 25mm Limb#1 | FE-LIMB | 5 | twin vertices | 0.647 | beam field (no FE solid) |
| TopCylLimbRetainer#2 | FE-RISER | 3 | twin vertices | 0.031 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| 25mm Limb#2 | FE-LIMB | 5 | twin vertices | 0.647 | beam field (no FE solid) |
| 25mm Limb#3 | FE-LIMB | 5 | twin vertices | 0.55 | beam field (no FE solid) |
| 25mm Limb#4 | FE-LIMB | 5 | twin vertices | 0.55 | beam field (no FE solid) |
| TopCylLimbRetainer#3 | FE-RISER | 3 | twin vertices | 0.034 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| FrontLimbHolder#2 | FE-RISER | 3 | twin vertices | 0.034 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| RearLimbHolder#2 | FE-RISER | 3 | twin vertices | 0.062 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| BottomCylLimbRetainer#2 | FE-RISER | 3 | twin vertices | 0.034 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| Tensioner#1 | FE-BOW | 3 | twin vertices | 0.446 | Symmetric half-model (sym_y -0.05): no display mesh (the FE boundary is half the part); uses the v1.1 twin-ver |
| CableKnob#1 | FE-KNOB | 3 | twin vertices | 0.013 | twin-vertex field: the FE knob's boundary differs +2.6 % in area from the px2_2026-12-07_final knob (limit 0.5 |
| CableKnob#2 | FE-KNOB | 3 | twin vertices | 0.01 | twin-vertex field: the FE knob's boundary differs +2.6 % in area from the px2_2026-12-07_final knob (limit 0.5 |
| SliderBody_MidPlate2#1 | FE-HANDLE | 1 | twin vertices | 0.095 | drawn on the twin vertices, as FE-COCK's plates (FE-COCK decision 12: FE-TEX self-test budget) |
| SliderBody_MidPlateV2#1 | FE-MOVE | 1 | dmesh | 0.161 |  |
| SliderBody_OutPlateV2#1 | FE-COCK | 1 | twin vertices | 0.528 | drawn on the twin vertices: a 2 x 14.5k-triangle display mesh pushed the FE-TEX self-test FE-on/off sample-ste |
| PlateSliderV3#1 | FE-COCK | 1 | twin vertices | 0.044 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| SliderBody_MidPlate2#2 | FE-HANDLE | 1 | twin vertices | 0.095 | drawn on the twin vertices, as FE-COCK's plates (FE-COCK decision 12: FE-TEX self-test budget) |
| MirrorSliderBody_OutPlateV2#1 | FE-COCK | 1 | twin vertices | 0.528 | drawn on the twin vertices: a 2 x 14.5k-triangle display mesh pushed the FE-TEX self-test FE-on/off sample-ste |
| MirrorSliderBody_MidPlateV2#1 | FE-MOVE | 1 | dmesh | 0.161 |  |
| TriggerRight#1 | FE-TRIG | 1 | twin vertices | 0.777 | FE body differs in surface area from the px2_2026-12-04 GLB by more than the 0.5 % display-mesh limit (Trigger |
| TriggerLeft#1 | FE-TRIG | 1 | twin vertices | 0.08 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| Sear#1 | FE-TRIG | 1 | twin vertices | 0.187 | FE body is the OCC-rebuilt CAD-D2 3-plate sear (docs/fe/trig/geom.py); its surface differs -4.3 % in area from |
| NutV2#1 | FE-TRIG | 1 | dmesh | 0.115 |  |
| PlateSliderV3_M#1 | FE-COCK | 1 | twin vertices | 0.044 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| TriggerReleaseBlock#1 | FE-TRIG | 1 | twin vertices | 0.018 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| EccentricBush#1 | FE-KNOB | 1 | twin vertices | 0.017 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| EccentricBush#2 | FE-KNOB | 1 | twin vertices | 0.017 | display mesh passes its checks; off for the FE-TEX sample-step budget (Decision 12) |
| PlateArm#1 | FE-COCK | 1 | twin vertices | 0.465 |  |
| ArmSpacer#1 | FE-HANDLE | 1 | twin vertices | 0.126 | drawn on the twin vertices, as FE-COCK's plates (FE-TEX self-test budget) |
| PlateArm_ M#1 | FE-COCK | 1 | twin vertices | 0.712 |  |
| PlateMidarmV2#1 | FE-COCK | 1 | twin vertices | 0.375 |  |
| PlateMidarmV2_M#1 | FE-COCK | 1 | twin vertices | 0.407 |  |

Structural parts without a field:

| Part | Why none |
|---|---|
| MirrorExtLimbClamp x2 | as ExtLimbClamp |
| MirrorLimbClampSpacer x2 | as LimbClampSpacer |
| ExtLimbClamp x2 | FE-KNOB Decision 11: field held back for Gabriel (DESIGN_LOCK 3) |
| LimbClampSpacer x2 | PLA spacer (TWIN-EXP2), clamp compression only; no study registered |
| RiserClamp x1 | FE-RISER: modelled as a rigid seat; its own stresses left to a later session |
| LimbCushion x4 | TPU cushion, not structural |
| HandleMiddle x1 | FE-HANDLE: as HandleLeft |
| HandleLeft x1 | FE-HANDLE: in the load path, hand bound 1.2-5.0 MPa (u <= 0.018); no sim gives the grip load |
| HandleRight x1 | FE-HANDLE: as HandleLeft |
| TopHandle x1 | FE-HANDLE: no sim loads it |
| HandleSwivel x1 | FE-HANDLE: grip, no sim gives the hand load or the lock |
| BoltHoldBracket x1 | as BoltHoldArm |
| BoltHoldArm x1 | bolt hold-down, no sim loads it; no study registered |
| FrontSpacer x2 | FE-HANDLE: clamp filler, uniform 12 MPa hand calc |
| BoltGuide x1 | FE-HANDLE: carries the bolt's weight only |
| FrontLock x1 | FE-HANDLE: no sim loads it (string off the carriage when stowed) |
| SliderSpacer x1 | FE-EXPORT Decision 7: field fails the peak check (-12.8 %); waits for the approximate tag or a twin-part solve |
| TriggerPivotPin x3 | pin (catalogue-like), no study registered |

Not structural FE targets (158 instances): fasteners, dowels, nuts, washers, springs, needles, pins, iglidur sliders and coatings, the three dyneema strings: 2x1 Oblong Slider, 2x1 Oblong Slider Trimmed, 2x10 Dowel, 2x2 Oblong Slider, 2x2 Oblong Slider_RearPin_D5, 3x10 Dowel, 3x27 Dowel, 3x33 Dowel, 3x7.5 Dowel, 4.3x0 Oblong Slider, 5x33 Dowel, 6X25, BoltHoldSpring, DIN6799_EClip_2mm, DetentWire, IgliCoating, LoadCableM_ext, LoadCableP_ext, LoadPrimaryString_ext, M2.5x16, M2x4 SetScrew, M3 4mm Thick Spacer, M3 Nut, M3 Washer, M3x16, M3x25, M3x4, M3x6, M3x8, M3x8 Countersunk, M4 Nut, M4 Washer, M4x12 Countersunk, M4x14, M4x18, M4x30, M4x8, M5 4mm Thick Spacer, M5x50, M6 Nut, M6 Washer, M6x16, M6x16 Countersunk, Mirror2x1 Oblong Slider Trimmed, Mirror6X25, MirrorM3x8 Countersunk, MirrorM4 Nut, MirrorM4 Washer, SafetyBolt, SafetyDetentWire, SafetyStopBolt, SearNeedle, SearRoller, SearRollerAxle, SearSpring, StopPin2x24, TriggerBlockDowel, TriggerPlunger, TriggerSpring.

Totals: 44 of 230 twin parts carry a field; limb beam fields list `pose_offset_max_mm` (no FE nodes) in the distance column.

## Decisions

1. **MidPlateV2 on a re-solve of MID-BR's pick on the final CAD (`0be9d9e03202f3f8`), not on `d1c49d1a973acd20`.**
   The acceptance named d1c49 because it was believed to be the post-groove CAD. It is not: d1c49 is the 12-04 plate
   minus MID-BR's drawn groove prism, and its surface sits up to **1.31 mm** off the final CAD plate at eight places
   (groove ends at x -37/-168, the front bridge x -11..5, z ~ -1 under the front, a rear feature at (-210, 5.5, 4.7);
   366 of 11,375 corner nodes > 0.1 mm, `measured`). The display mesh refuses it (corner limit 0.1 mm), and the
   moving-load field needs the display mesh, so d1c49 cannot carry FE-MOVE's field on the final set. Alternatives:
   (a) d1c49 as a plain twin-vertex field: drops Gabriel's moving-load field from both mid plates; (b) relax the 0.1 mm
   corner limit: not mine (rule 6); (c) re-solve the same case (same loads, supports, ties, refinement, `pick_case(front_y_held=True,
   final_cad=True)` in `docs/fe/crosscheck/mid_br.py`) on the final CAD plates: one Winder solve (305 s). Chose (c): it
   is what the spec asks when a part's geometry changed. d1c49's station cache (`moving_midplate_v2`) was solved
   first and stays in the FE cache (`docs/fe/fe_move/stations_d1c49_summary.json`, reference vs CalculiX -0.08 %).
   Result: governing peak **115.3 MPa** at the CAD groove edge (2.23, 6.20, 10.70), u 0.253 of 455 MPa, **not
   converged** (81.3 / 104.5 / 115.3 MPa over three halvings, +9.3 % last; `simulated`); written in the entry's
   `accuracy` note (FE-MOVE's field is already tagged approximate, Gabriel 12-08).
2. **Moving-load stations re-solved on that mesh** (`docs/fe/fe_move/stations_midplate.py --final`, cache
   `moving_midplate_v3`, FE-MOVE's three paths and contact patch, 387 stations). FE-MOVE's in-house solver held the plate
   alone; this case ties MidPlateV2 to OutPlateV2 at the front screws, so the script adds the tie as a penalty on the
   mean-ring-displacement constraint (1e3 x the largest stiffness diagonal; 1e6 ill-conditioned the factor: +850 %;
   1e4: -1.72 % with an 18x larger residual). Check against CalculiX's own solution of the reference pick load:
   displacements equal to 0.03 % (1.5949 vs 1.5945 mm); bridge-window peak -0.58 % (p95 node difference 0.62 %) (an identical earlier run gave
   -1.34 %: about 1 % of solver noise from the penalty). My script's guard is 2 %, the moving export's own self-check 2
   limit. Peak memory 3.6-4.1 GB (over the ~3 GB guideline; single job, PC not otherwise loaded by me).
3. **CableKnob: shifted, not re-solved (`translate_B`).** CAD-A3 moved both knobs to TENS-OPT (b) without changing
   their shape: the final knob vertices equal the 12-04 ones plus (-2.30943, +/-10.82231, 0.00009) mm to 8e-6 mm, and
   FE-KNOB's loads already use knob (b)'s cable directions. `tools/fe/twin.py` gets a manifest option `translate_B`
   (per target, applied after mirroring, `not_converged` balls move with it, recorded in the field JSON and in the
   up-to-date test). Alternative: re-solve FE-KNOB at the new place: same answer at the cost of 6 Winder solves.
4. **Cam group: shifted too.** In the final CAD the whole cam group (LeftCam, MirrorLeftCam, the four LimbClamps) sits
   rigidly 0.097 mm from 12-04: (-0.004614, -0.049785 / -0.050210 on the mirror side, +0.083075) mm, same tessellation,
   per-vertex spread < 8e-6 mm (`measured`). Without the shift no twin vertex coincides with an FE node (0 instead of
   1428 cam / 376 clamp) and the field check (>= 20 coinciding points) fails; with it every field passes (28-413
   coinciding points, peaks within 0.02 %). Re-solving the cam or clamp on the STEP would not help (the STEP sits at
   the old place).
5. **Tensioner: re-map only** (max vertex-to-FE 0.442-0.446 mm < 0.5 mm on the post-CAD-A3 GLB): `allow_cad_mismatch`
   and its note removed. Its S-root peak lies between coarse twin vertices (-10.75 % on the nearest one), so the entry
   takes `peak_to_nearest_vertex` (FE-CAM's opt-in: the FE peak is carried onto that vertex, never lowering a value);
   FE-BOW's numbers are unchanged (same solves), so `docs/handoffs/FE-BOW.md` needs no new section.
   **LimbClamp: re-map only** (max 0.092-0.105 mm after the cam-group shift). Neither needed a re-solve.
6. **Display mesh for every part whose dmesh checks pass on the final set** (spec: "dmesh for every part"): newly on
   for EccentricBush x2, the five retainers, Rear/FrontLimbHolder x2, TriggerLeft, TriggerReleaseBlock, PlateSliderV3
   L/R, and MidPlateV2 x2 (as before). The others stay on twin vertices with the failing check written in their
   `display_mesh_note` (coverage table): FE body differs in area (LimbClamp +3.2 %, ArmSpacer +4.4 %, LeftCam -1.1 %,
   Sear -4.3 %, TriggerRight +1 %, risers +63 %, knob +2.6 %), corners off (OutPlateV2 0.86 mm, MidPlate2 1.62 mm),
   half model (Tensioner), beam field (limbs), or FE-COCK decision 12 (PlateArm/PlateMidarmV2: FE-TEX self-test
   budget, kept). Alternative: force dmesh everywhere: the exporter refuses those (its limits are not mine to move).
   **Superseded by Decision 12** for the 13 new display meshes (FE-TEX sample-step budget): main's set stays.
7. **FE-COCK's CAR-W carriage registered** (FE-COCK left it to FE-EXPORT: `MESH_SET_HAS_CARW_SPACER = True` in
   `docs/fe/cocking/export_cock.py`): PlateSliderV3 L/R map with max 0.044 mm, so no mismatch flag and a display mesh;
   their peaks sit 0.26-0.27 mm inside the wall (`fe_node`, as FE-COCK's OutPlateV2). **SliderSpacer is not
   registered:** its field maps (0.028 mm) but the twin peak reads -12.8 % (FE 204.0 MPa, 0.73 mm from the nearest
   vertex, element 0.14 mm; no projection applies), so it fails the field check; it waits for Gabriel's approximate tag
   (DESIGN_LOCK 3) or a twin-part solve (`SPACER_FIELD_OK` in `export_cock.py`). PlateMidarmV2_M (12-04 cad-mismatch
   flag no longer raised at 0.41 mm) reads -16 % on its nearest vertex: `fe_node` added in `export_cock.py`.
8. **Tests pinned to the 12-04 state, updated as TWIN-EXP2 Decision 8 asked**: `tests/test_fe_dmesh.py` and
   `tools/fe/test_fe.py` use the registered MidPlate study `0be9d9e03202f3f8` (a1c13 no longer maps on the default set)
   and the new pinned dmesh counts; `tests/test_fe_move.py` the new governing peak; `tests/test_fe_bow.py` the
   Tensioner without the mismatch flag (now asserted <= 0.5 mm, stricter) and its vertex count from the GLB;
   `tests/test_fe_cock.py` the two carriage entries; `test_va_look.py` the three CAD-A3 `*_ext` strings. No threshold
   moved. `tools/fe/test_fe.py`'s not-converged masking test maps the 0be9d study with `fe_node`, as the registered
   entry does; `tests/test_fe_export.py` checks limb beam fields' `pose_offset_max_mm` (they have no FE nodes, so no
   `max_vertex_to_fe_mm`). The FE-MOVE `_check` data (`moving_5samples.*`) were regenerated with `px2_twin/twin/checks/fe_move_check_data.py`.
9. **PlateMidarmV2#1 gets `fe_node` too** (its 12-04 mismatch flag is no longer raised at 0.375 mm; its peak reads
   -25.8 % on the nearest coarse vertex, element 0.28 mm): carried onto the nearest FE-node vertex, as its mirror.
10. **Orphans removed:** the two 12-04 MidPlate display meshes (`dmesh_859c44da6b8b.*`, `dmesh_944c0ad69b2c.*`, 2.2 MB)
    that no field references any more (`git rm` of those files only).

11. **Lite display level and the MidPlateV2 peak (`tests/test_fe_dmesh.py`).** On `0be9d` the governing window peak
    (115.26 MPa) sits on a C3D10 mid-side node; the lite level holds corner nodes only and reads **102.3 MPa (-11.2 %)**
    in the MID-BR window (`simulated`, the same solve). FE-DMESH's 12-04 plate had its peak on a corner node, which is
    why its test asked both levels for the governing peak within 0.1 %. The test now asks: full within 0.1 % (unchanged),
    lite equal to the exact FE value of its own nodes, and lite within 0.1 % whenever the window peak is a corner node.
    No limit moved; the rule that the evidence disproved is "the peak is always a corner node". Alternatives: (a) put
    the peak's mid node into lite: the dmesh is geometry shared by every load case, so a load-dependent lite breaks
    FE-DMESH's one-geometry design; (b) leave the test failing. The legend still shows the governing peak, and full
    detail (any GPU renderer) shows it exactly. The self-test fixture "drop one tet -> not closed" now drops a tet that
    touches the boundary along an edge (the new mesh's last tet is interior: its cavity is closed, and the corner check
    caught it instead), found by `_edge_touching_tet` rather than an index.
12. **Display meshes back to main's set (MidPlateV2 x2, NutV2); Decision 6's 13 new ones off.** With them on (about
    150k lite vertices against about 25k on main) the FE-TEX browser self-test read an FE-on/off sample-step ratio of
    **1.51** (limit 1.15, `measured`, SwiftShader; main passes at 1.06-1.09). The parts (EccentricBush x2, five
    retainers, Front/RearLimbHolder x2, TriggerLeft, TriggerReleaseBlock, PlateSliderV3 L/R) go back to their twin-vertex
    fields with a `display_mesh_note`, as FE-COCK decision 12 did for its plates; their dmesh files (142, all added on
    this branch) are `git rm`ed; `export-all` re-wrote 33 fields, all checks passing. Their display meshes pass every
    geometric check and can come back when the FE-on sample step gets cheaper (an idea, not this task). Alternative:
    raise the 1.15 limit: not mine (rule 6).
13. **FE-CAM's stored geometry check re-run on the final GLB** (`docs/fe/cam/cam_geom.py::check_geometry_and_mirror`,
    `geometry_and_mirror` in `docs/fe/cam/results.json`): its test pins the GLB hash it checked. Both cams moved about
    0.05 mm in -y (Decision 4: left -0.049784, right -0.050211 mm), so the raw final GLB is 0.10 mm off mirror
    symmetry about y = 0 (FE-CAM limit 0.01 mm, `measured`). The mirror relation is a property of the shapes, so the
    check now takes each side's recorded `translate_B` off first: bbox error 0.0 mm, median vertex distance 5e-6 mm
    (limit 1e-3), `mirror_relation_verified` true; the shifts are written in the block. `tests/test_fe_cam.py` reads the
    part name from the mirror entry (now a dict with `translate_B`) and compares the mirrored `not_converged` y with each
    field's recorded shift taken off (tolerance 0.01 mm unchanged). Alternative: drop the 0.1 mm into the tolerance: no
    (rule 6). The 0.1 mm asymmetry is the CAD's (CAD-A3), not the FE's: an idea for a CAD check, not this task.

## Checks run
- `python -m tools.fe export-all` on `px2_2026-12-07_final`: 90 fields, then `0 exported, 90 skipped`.
- Every field: >= 20 coinciding points within 5 %, governing peak within one element and 5 % (or a written mismatch flag); `tools/fe/test_fe.py::test_fe_field_demo_export` passes on all 90.
- MidPlateV2: twin governing peak 115.26 MPa = FE 115.26 (`fe_node`, nearest vertex 0.05 mm, element 0.12 mm); moving self-check 2: station reference 116.31 vs 115.26 MPa (+0.91 %).
- Targeted: `tests/test_line_endings.py tools/fe/test_fe.py tests/test_fe_export.py` all pass.
- Continuation 1 (12-09 15:15-16:40), one file at a time: test_line_endings, tools/fe/test_fe.py, test_fe_export,
  fe_move, fe_bow, fe_cock, fe_knob, fe_riser, fe_trig, fe_handle, fe_limb, fe_live, test_va_look pass; fe_dmesh (2) and
  fe_cam (2) failed and are fixed (Decisions 11, 13); after Decisions 12-13: `tests/test_line_endings.py
  tools/fe/test_fe.py tests/test_fe_export.py tests/test_fe_riser.py tests/test_fe_trig.py tests/test_fe_knob.py
  tests/test_fe_cock.py tests/test_fe_cam.py tests/test_fe_bow.py` **199 passed**.
- FE-TEX browser self-test (`px2_twin/web/3d/test_fe_tex.py::test_fe_tex_browser_selftest`), three runs: run 1
  (13 extra dmesh) `sample_step_ratio 1.509` and the lite peak probe failed; run 2 (Decision 12) ratio **1.088**; run 3
  (Decision 11 in `fe_check.js`) ratio **1.074**, `vertex_probe_ok` and `dmesh_ok` true (full peak vertex 0.0006 mm,
  u 0.2534 vs 0.2533). Runs 2-3 still fail on **`fe_live.fallback_ok`** only (see Next steps).

## Next steps

Everything above is committed. One failure is left: the FE-TEX browser self-test's `fe_live.fallback_ok`
(`fallback_scale_calls 0`). In it, `fe_check.js` (about line 875) gives the simulated old-server
`/api/fe_fields/scale` answer 100 x 20 ms = 2 s to arrive. The endpoint's old-path median was 1446 ms in run 1 (passed)
and 1841 / 1560 ms in runs 2-3 (failed). Cause (`measured`, `scratch/time_scale.py`, cProfile on
`compute_fe_scales` for p2_pick at 300 gr with the memo cleared): 1.14-2.05 s per call, of which
`px2_twin/twin/fe_moving.py::live_u_peaks` takes **0.95 s**. FE-MOVE measured 0.24 s for the same function on main's
moving field. This branch's moving field is the final-CAD MidPlateV2 (`moving_midplate_v3`, Decision 2, dmesh full
44,650 vertices per side). What is left:
1. Find why `live_u_peaks` is about 4x slower on the v3 field. Measured here (`scratch/mv_stats.py`, not committed:
   it wraps `fe_fields.live_u_peaks` during one `compute_fe_scales` call):
   V 44,650, n_coarse 51, window 32, n_fine 401, 108,114 fine rows, `has_overlap` true, **79 active samples x 2 pins**,
   0.92-1.2 s. cProfile puts 1.1 s in the function's own array passes (`searchsorted` 0.04 s, `unique` 0.04 s), so the
   cost is the V x 6 float32 passes per sample (about 12-15 ms each). Main's 12-04 field had V about 39,768, so compare
   main's number of active samples. `c_t` is C-contiguous (51 x 44,650 x 6 float32). First thing to try (written,
   not verified, reverted at hand-over because the timeline would not warm in a second process while the dmesh tests
   ran): in the fine-window loop, `rows = f6_s[idx]` copies all 32 window columns (108,114 x 32 x 6 float32 in all)
   per pin per sample, but only columns `b` and `b + 1` are used. Gather `f6_s[idx, b]` and `f6_s[idx, b + 1]`
   directly (with `idx = np.arange(lo, hi)` in the no-overlap branch). The values are the same; check that they are
   bit-identical against the old function on captured inputs, and time both. Then make it faster without changing a value. Options: vectorise the per-pin
   fine-window loop, or evaluate the peak on the corner (lite) prefix plus the fine-window vertices only, if that
   gives the same peak (check with `tests/test_fe_move.py`).
   Do not raise the 2 s wait: FE-MOVE already refused that (rule 6).
2. Re-run `python -m pytest -q -s px2_twin/web/3d/test_fe_tex.py -k browser` alone (about 10 min, output to a file).
   It must show `pass: true` with `sample_step_ratio <= 1.15`.
3. Re-run `tests/test_fe_dmesh.py tests/test_fe_move.py tests/test_fe_live.py` after the manifest change of Decision
   12: the two edited dmesh tests passed before it; the full files were still running at hand-over.
