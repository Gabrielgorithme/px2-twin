# CAD-12: third read of the latch zone (2026-12-01, MSI)

Read-only. Twelve part documents were each opened alone in SolidWorks (`OpenDoc6` options 3 = Silent|ReadOnly), read, and closed with `CloseDoc`. None was rebuilt or saved, and every file time was the same before and after. Two assembly files were queried closed, through `GetDocumentDependencies2`. PX2.SLDASM was not opened. Frame B, Load configuration, saved pose. Part frames are mapped with the CAD-01 Load transforms.

Data: `data/cad_snapshots/2026-12-01_asbuilt_3.json`, built by `data/cad_exports/tools/build_cad12.py` from `data/cad_exports/2026-12-01_CAD-12_raw/` (155/155 self-checks). Figures are made by `data/cad_exports/tools/figs_cad12.py`. CAD-02's snapshot `2026-12-01_asbuilt.json` is not edited.

Provenance: every number is geometry read from the CAD (nominal) unless it says "derived" (computed here from that geometry) or `assumed`. Nothing is measured. Nut, sear and trigger are rotationally free in the CAD, so **no contact below is a latched result**.

**State of the CAD: before CAD-03.** The part documents were read on 2026-12-01 before 13:07. CAD-03 then edited the CAD: from 13:27 it saved SliderBody_MidPlateV2 and its mirror, then the A. Slider mates. Its audit #2 passed at 20:28. This file describes the CAD **before** those edits. Two CAD-03 edits touch what is read here (cited from `2026-12-01_CAD-03_edits.json` on `task/CAD-03`; not read here):
- `P2_mid_rear_relief`: for x ≤ −189.5 the MidPlateV2 material moves from |y| 3.5…5.5 to |y| 5.5…7.5. Coincident35, Distance3 and Distance4 were re-aligned; the trigger and sear did not move.
- `IF3_trigger_spring_support`: the d1.6 hole that places TriggerSpringSupport-1 moves z 12.8194 → 13.0500. Support T becomes (−213.9848, 5.5, 13.0500).

The keys these edits supersede are listed in `cad_state.superseded_by_CAD03`:
- the MidPlateV2 rows on the sear and trigger axes;
- the TriggerSpringSupport pose, seat, plate holes and mates;
- the seat-to-seat line.

The nut axis is not superseded (x −185.99 is in the unchanged zone), and neither is anything in §§1, 2, 5, 6 and 7. Derived, not read: `cad_state.seat_line_after_CAD03_derived` gives the seat line with the support shifted by +0.2306 z. It is 11.4740 mm along (0.7215, 0, 0.6924), 37.7° off the trigger seat axis and 23.8° off the support seat axis. A read after CAD-03 replaces it.

**Outward normals.** The rule is outward = −n_raw if `FaceInSurfaceSense()` is true, else +n_raw. It was checked on every planar face of the eight parts against the CAD-01 STL normals, with 0 disagreements (`outward_normals`). The raw field `n_out` that my reader wrote uses the opposite rule and is wrong. The builder does not use it.

## 1. Closer bushing (2x1 Oblong Slider Trimmed-1, Mirror…-2)
- Dimensions: `D1@Sketch1` 2.05, `D2` 1.8, `D3` 3.0, `D4` 6.0, `D1@Boss-Extrude1` 1.0 (flange), `D1@Boss-Extrude2` 4.0 (oblong), `D1@Cut-Extrude1` 10.0 (the trim), `D1@Fillet2` 0.5.
- Y band 2.5 to 7.5 (flange y 2.5 to 3.5, oblong y 3.5 to 7.5); the mirror half is at −7.5 to −2.5. Faces at y 2.5 (18.788 mm²), 3.5 (5.274 mm²) and 7.5 (13.514 mm²) are exported as exact loops, both at stow (CAD-01 Load) and at full draw (CAD-02 offline transform, not a solve). Key `closer_bushing`.
- The angle is set by `Parallel14` (A. Slider): a planar face of the bushing is kept parallel to an A. Slider plane, so the bushing keeps its stow angle in every pose. It rides `Concentric48` on the 3x7.5 Dowel and `Coincident51` on MidPlateV2.
- The CAD-02 warning still stands: the stadium is 5.90 tall in a 4.2 slot at full draw.

## 2. Nut stop
- **None modelled.** No part, pin or face is placed to stop NutV2. The sweep below finds the sear first in both directions.
- **The "empty d3.0 hole at B(−184.7863, 19.8156)" is not a hole.** It is the face of `Fillet2` (R 1.5) of **SliderBody_MidPlate2**, not MidPlateV2. The face is concave, spans 57.5°, has an area of 4.519 mm² (a full d3.0 hole would be 28.27 mm²) and one loop. It sits in both MidPlate2 instances at y 7.5 to 10.5 and −10.5 to −7.5, outside the nut band (±3.4). It rounds a corner of `Cut-Extrude2`, an in-context cut (`Sketch3`: R 2.5 about the nut pivot, 60° and 75°). CAD-02's "empty hole, possibly a former stop pin" is withdrawn. What the cut is for is not in the CAD.
- Derived from the CAD-01 meshes plus the exact nut outline (`nut_stop.mesh_rotation_sweep`): turning the nut about its pivot, the first new contact is the sear in both directions. It comes at +0.1° (front down) and at −3.6°, at y −3.3, 0 and 3.3 alike. The saved pose already overlaps the sear by 0.00098 mm².

## 3. Pivot screws (section through the screws: `CAD-12_figures/pivot_screws_section.png`)
- The part file is `Fasteners/M3/M3x35-23.SLDPRT` for all three instances. `D3@Sketch1` = **23.0 under the head**, made of a shank r 1.45 (`D2`) over 15.0 (`D5`) and then a plain r 1.35 cylinder over 8.0. The head is r 2.75 × 2.9 with a 2.5 hex 2.0 deep. **No thread is modelled**: there is no cosmetic thread. That the r 1.35 length is the thread is `assumed`.
- **Name or length (CAD-1796118163):** the model length 23.0 is the CAD. The file `M3x35.SLDPRT` next to it has `D3` 35.0 and `D5` 20.0 with the same head and radii. "M3x35-23" is that screw shortened to 23. Nothing was renamed.
- Along every pivot, the head underside is at y 12.5 (on the OutPlate face, `Coincident36`), the shank runs y −2.5 to 12.5, the r 1.35 section runs −10.5 to −2.5, and the **tip is at y −10.5**.

| Pivot (B x, z) | Part | Bore r | y | On shank r 1.45 | On r 1.35 | Radial clearance shank / r 1.35 |
|---|---|---|---|---|---|---|
| nut (−185.9867, 16.0) | NutV2-1 | 1.5 | −3.4…3.4 | 5.90 | **0.90** | 0.05 / 0.15 |
| sear (−195.0898, 14.3135) | Sear-1 | 1.5 | −5.25…5.25 | 7.75 | **2.75** | 0.05 / 0.15 |
| trigger (−215.8867, 6.0) | TriggerLeft-1 | 1.5 | 0…5.25 | 5.25 | 0 | 0.05 / – |
| trigger | TriggerRight-1 | 1.5 | −5.25…0 | 2.50 | **2.75** | 0.05 / 0.15 |

This confirms VIS-07's envelope (r 1.35 below y −2.5; nut 0.90, sear 2.75, TriggerRight 2.75) from the fastener document. Plates on each axis, all with d3.0 holes: OutPlateV2 (10.5…12.5), MidPlate2 (7.5…10.5), MidPlateV2 (3.5…7.5 at the nut, 3.5…5.5 at the sear and trigger), and the mirror parts.

- **Bearing table (`pivot_pins.<pivot>.bores_along_the_axis`).** It holds only full 360° concave bores, checked by `pivot_bearing_rows_are_full_concave_bores`. Concavity comes from the CAD-01 mesh normals. Coaxial faces that are not bores go to `coaxial_faces_not_bores`, with their nature and no bearing length or clearance:
  - Sear-1 Boss-Extrude1 r 2.85: convex, 97.8°. This is the outside of the sear around its pivot.
  - SliderBody_MidPlate2-1/-2 Cut-Extrude2 r 2.5: convex, 102.5°. This is the plate edge around the nut pivot that the R 1.5 Fillet2 of §2 blends into.
  - Audit CAD-12.1 finding 1: the first submission listed these with bearing lengths. That is corrected here.
- **P2 overlap, not a bearing.** In this pre-CAD-03 read, MidPlateV2 and its mirror have material and a d3.0 bore at |y| 3.5…5.5 on the sear and trigger axes. That overlaps the sear (±5.25) by 1.75 mm per side, and TriggerLeft (0…5.25) and TriggerRight (−5.25…0) by 1.75 mm each (`y_overlap_plate_and_moving_part`, hatched in the figure). A plate and a moving part cannot share that y. This is the known P2 interference: trigger_v2 04_handoff P2, and CAD-03.1 gives 1061 mm³. TriggerSpringSupport-1 (±5.5) overlaps the same material by 2.0 mm per side. CAD-03 moved the plate's inner face there to |y| 5.5, so these rows and the shank lengths in the MidPlateV2 rows on these two axes are superseded. The bores of the moving parts are not affected.

- **New: the screws reach no thread.** The only d2.5 holes on these axes (tap-drill size; that they are tapped is `assumed`) are in **MirrorSliderBody_OutPlateV2-2, y −12.5 to −10.5**. Every screw tip stops at y −10.5, flush with that plate's inner face, so 0.0 mm of screw is in the tapped plate. Nothing else on the axes is threaded and there is no nut. A screw 25.0 under the head would end flush with the plate's outer face at −12.5 (derived). As modelled, nothing retains the three pivot screws. This is filed to SUP and TRIG as a CAD-03 candidate. It is not corrected here.
- Other pins at the latch parts: M3x6-1 (TriggerRight, `Concentric28`/`Coincident33`, counterbore r 2.9) and M3x4-1 (`Concentric29`/`Coincident34`, into TriggerLeft's d2.5 tap drill at B(−218.58, −34.09)). Both hold the two trigger halves together. They are named here but their y extents were not read.

## 4. Springs
- **None modelled**, in any configuration and suppressed ones included. PX2.SLDASM (Preload, Load) references 99 files, and the only spring part is BoltSpring (A. Handles, the bolt spring). A. Slider.SLDASM has one configuration and no spring part. The Sear, TriggerLeft, TriggerRight and TriggerSpringSupport part documents each have one configuration and no spring feature or sketch.
- Trigger spring seats (derived, saved pose):
  - Trigger side: the spot face, floor centre B(−224.2716, 6.2369), axis (0.147, 0, 0.989) (CAD-02, cited).
  - TriggerSpringSupport side: `Cut-Extrude3`, d4.2 × 1.0, floor centre B(−215.9928, 0, 13.9508), floor outward normal (−0.940, 0, −0.342).
  - Seat to seat: **11.3156 mm** along (0.732, 0, 0.682). The line is 38.6° off the trigger seat axis and 23.0° off the support seat axis. A spring between them is `assumed`. **This is pre-CAD-03 and superseded.** The support moved +0.2306 z. Derived: 11.4740 mm, 37.7° and 23.8° (`cad_state.seat_line_after_CAD03_derived`).
- Sear spring: the blind hole d1.6 × 2.5 (CAD-02). There is no opposite seat in the CAD. A ray out of the hole along its axis (derived, meshes at y 0) first meets Tensioner-1 at 7.5 mm.

## 5. NutV2 head (section through the head: `CAD-12_figures/nut_head_sections.png`)
- String groove: a cylinder **r 2.25** (`D3@Sketch1`) about B(−184.1053, 25.0831) for |y| 0.99…2.9. It rolls out through the `Fillet4` torus (R 2.75 about the groove axis, r 0.5) to the **r 2.75** arc of the ±3.4 flats.
- Slot (`Cut-Extrude1`, `D1@Sketch2` 1.5, `D2` 4.884): walls at y ±1.5 (11.2 mm² each). **The floor is the R 1.5 cylinder of Cut-Extrude1 itself**, axis through B(−179.2463, 0, 24.0892), direction (−0.9999, 0, −0.0131), x −184.29…−179.25. At x −184.0 the floor z is 22.527 (y 0), 22.909 (y 1.0) and 24.027 (y 1.5); the table is in `nut_head.slot.floor.z_floor_by_x_y`. The request's "Fillet5" is the claw-tip R 1.5 at B(−181.556, 27.833) instead.
- Exact sections at y 0, 0.5, 1.0, 1.25, 1.49, 1.51, 2.0, 2.5 and 3.0 are exported as loops. The area outside the ±3.4 flat outline is the material the groove keeps between r 2.25 and 2.75:

| y | 0 | 1.0 | 1.49 | 1.51–2.5 | 3.0 |
|---|---|---|---|---|---|
| section mm² | 97.91 | 99.68 | 102.92 | 114.62 | 114.57 |
| outside the flat outline mm² | 0.20 | 0.65 | 1.34 | 3.31 | 3.27 |
| flat outline missing here mm² | 13.60 | 12.27 | 9.72 | 0.0002 | 0 |

TRIG-16's 1.878 mm² is not reproduced at any single y. The read gives 3.31 mm² for 1.5 < |y| < 2.9.

## 6. Contacts in the saved pose (free parts, not latched)
- **Nut–sear: overlap, not a gap.** The sear vertex B(−190.2231, 16.9307) lies **0.0140 mm** inside the NutV2 lobe top flat (normal (−0.013, 0, 1.000)), from (−191.3723, 16.9297) to (−189.8725, 16.9493). That vertex is the edge between the sear's Chamfer1 face and its nose underside flat (normal (−0.101, 0, −0.995)). Overlap area **0.00098 mm²** over x −190.345…−190.206, along the whole 6.8 mm. This supersedes CAD-02's `min_gap_mm_in_saved_pose` 0.0949: that value is the distance from the nut corner to the sear notch arc R 1.25 about (−191.261, 15.780), and it is reproduced as such. VIS-07 is confirmed.
- **Sear underside flat:** 0.9159 mm long. The nut corner (the lobe top flat meeting the R 5.4652 flank) sits **0.227 mm** past its rear end, across from the concave R 1.25 notch arc, 0.0949 mm from it.
- **Sear `Sketch3`:** a stadium of two R 2.5 arcs with centres 1.5 apart (`D1` 3.0, `D2` 2.5, `D3` 1.5). It is the last feature in the tree and no feature uses it.
- **Sear–trigger: 0.0423 mm.** The sear point B(−206.9532, 8.1105) is on the concave R 1.25 about (−205.8134, 7.5973). The trigger point B(−206.9147, 8.0931) is on `Fillet1` R 0.25 (convex) about (−206.6867, 7.9905), at the y 0 and ±5.25 faces of both halves. The trigger blend sections give nothing closer. TRIG-16 had 0.042 and CAD-09 had 0.049.

## 7. Trigger faces read again, and the blend for 3.75 < |y| < 5.25
- Every y face of each half was read from its own part document; nothing is mirrored. Edges are trimmed to the face vertices. Each loop's area equals the API face area to 0.02 mm² (`loop_area_vs_face_area`).
- SUP 05:50: no vertex of the TriggerRight y −3.75 face lies on the r 1.25 circle about B(−218.5814, −34.0865). The points-only edges of CAD-02 do not occur in this read, and every analytic join closes within 1e-4.
- Joins with spline or intersection edges keep SolidWorks' tolerant-edge gaps, at most 0.0026 mm (`loop_join_gaps`).
- The halves are not mirror images in area. The y 0 face is 652.70 (left) against 647.82 mm² (right), and ±5.25 is 340.62 against 319.08. TriggerLeft has the d2.5 tap drill and TriggerRight the r 2.9 counterbore: π(2.9² − 1.25²) = 21.5 mm² (derived).
- Blend features (`trigger_blend.*.faces_by_feature`, with dimensions):
  - `VarFillet1` (D0 1.0, D01 5.0, D02 1.0, D03 1.0, D04 0, D05 0): three non-analytic faces starting at |y| 2.75 on the blade (face boxes; one box reaches |y| 6.51, beyond the part, so these boxes are loose; the sections give the real extent).
  - `Fillet7`: torus, tube r 20 (`D1@Fillet7` 20.0), |y| 3.745…5.255, x −231.95…−219.83, z −24.83…−7.18. This is the lobe-to-blade blend.
  - `Chamfer4` 0.5: two non-analytic faces and one cone.
  - `Fillet4` R 3.0.
- Exact sections (area, lowest z):

| \|y\| | 3.75 | 3.76 | 3.8 | 4.0 | 4.25 | 4.5 | 4.76 | 4.8 | 5.0 | 5.2 |
|---|---|---|---|---|---|---|---|---|---|---|
| Left mm² | 444.84 | 437.81 | 428.13 | 404.82 | 386.78 | 372.82 | 360.48 | 358.71 | 350.26 | 342.47 |
| Left lowest z | −24.88 | −24.24 | −23.46 | −21.75 | −20.52 | −19.60 | −18.83 | −18.73 | −18.23 | −17.78 |
| Right mm² | – | 416.30 | 406.62 | 383.30 | 365.27 | 351.31 | 338.97 | 337.19 | 328.74 | 320.96 |
| Right lowest z | – | −24.24 | −23.46 | −21.75 | −20.52 | −19.60 | −18.83 | −18.73 | −18.23 | −17.78 |

The sections at 4.7/4.74/4.75 failed in the modeler (error 1058) and are not given. CAD-02's band 3.75…5.25 ("outer face outline") understates the section: at |y| 3.76 it is 437.8 mm² against 340.6, and the lowest z is −24.24 against −17.67.

## 8. TriggerSpringSupport-1
- Y band ±5.5. End faces at ±5.5 (16.285 mm²) and counterbore floors at ±3.1 (9.103 mm²) are exported as loops.
- Bore d2.1 for |y| < 3.1, with d4.0 counterbores 2.4 deep at each end (`Cut-Extrude1/2`).
- The seat is `Cut-Extrude3`, d4.2 × 1.0 (above).
- Placement: `Concentric30` (the MidPlateV2 d1.6 hole, `Cut-Extrude5`, with the d2.1 bore), `Coincident35` (end face on MidPlateV2 at y 5.5) and `Angle1` 160.0°. It is fixed to the slider body. **No pin is modelled on its axis**; the d1.6 plate holes are empty. They are MidPlateV2 `Cut-Extrude5` r 0.8 and its mirror, at |y| 3.5…5.5 on the bore axis B(−213.9848, 12.8194) (`plate_holes_on_its_axis`). The first submission searched the seat axis and listed none.
- Pose: CAD-01 Load transform, T (−213.9848, 5.5, 12.8194). **Pre-CAD-03.** CAD-03 moved it to z 13.0500. Before CAD-03, the support (±5.5) sat 2.0 mm per side inside the MidPlateV2 material at |y| 3.5…5.5 (P2, §3).

## Not read
- Anything that needs PX2.SLDASM open: interference in the assembly, a solve at full draw, and the Preload configuration.
- The y extents of M3x6-1 and M3x4-1.
- Whether the d2.5 holes are tapped: there is no cosmetic thread, so this is `assumed`.
- Trigger sections at |y| 4.7 to 4.75 (modeler error 1058).
- What Cut-Extrude2 of MidPlate2 and the sear's Sketch3 were made for.
