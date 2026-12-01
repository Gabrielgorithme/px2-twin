# CAD-12 Third read: what the latch run still lacks
Branch `task/CAD-12`, 2026-12-01, MSI, one session. Read-only: twelve part documents were each opened alone, read-only, and closed unsaved, with file times unchanged. PX2.SLDASM was not opened. No SolidWorks hang. 15 short MCP calls, each under 10 s. Lock taken and released.

All numbers are geometry read from the CAD (nominal), in frame B, Load configuration, saved pose. "Derived" means computed here from that geometry; `assumed` is labelled where it applies. Nothing is measured.

## Result
- `data/cad_snapshots/2026-12-01_asbuilt_3.json` (1.3 MB), built by `data/cad_exports/tools/build_cad12.py` (+ `cad12_geom.py`) from the committed raw reads in `data/cad_exports/2026-12-01_CAD-12_raw/`. **150/150 self-checks**: each computes against the raw reads, the CAD-01 meshes, or CAD-02. None is a constant.
- Doc: `docs/cad/CAD-12_latch_read.md`, with `CAD-12_figures/nut_head_sections.png` (section through the nut head) and `pivot_screws_section.png` (section through the three pivot screws).
- Reader: `data/cad_exports/tools/sw_reads_cad12.py`.

| Item | Read |
|---|---|
| Nut–sear, saved pose | **Overlap 0.0140 mm, 0.00098 mm²** over x −190.345…−190.206. The sear vertex B(−190.2231, 16.9307), on the edge between Chamfer1 and the nose underside flat, is inside the NutV2 lobe top flat. CAD-02's 0.0949 is the nut corner to the sear R 1.25 notch arc. Key `nut_sear_least_distance`, which names the superseded key |
| Sear underside flat | 0.9159 mm. The nut corner sits 0.227 past its rear end, 0.0949 from the R 1.25 notch |
| Sear–trigger | 0.0423 mm: sear concave R 1.25 against trigger `Fillet1` R 0.25 (convex), at B(−206.953, 8.111)/(−206.915, 8.093). Nothing closer in the blend sections |
| Pivot screws | Model length 23.0 under the head (`D3@Sketch1`). Shank r 1.45, y −2.5…12.5; r 1.35, y −10.5…−2.5; tip −10.5. On r 1.35: nut 0.90, sear 2.75, TriggerRight 2.75. Clearance 0.05 on the shank, 0.15 on r 1.35. "M3x35-23" = M3x35.SLDPRT (D3 35, D5 20) shortened. **The tip ends flush with the only d2.5 holes (MirrorSliderBody_OutPlateV2, y −12.5…−10.5): 0 mm in the tapped plate** |
| Nut stop | None modelled. The "d3.0 hole" at B(−184.7863, 19.8156) is a concave `Fillet2` R 1.5 face (57.5°) of **SliderBody_MidPlate2**, y ±7.5…10.5, outside the nut band. Mesh sweep (derived): the first contact either way is the sear, at +0.1° and −3.6° |
| Springs | None modelled, in any configuration. The only spring part in PX2 is BoltSpring. Trigger seats are 11.3156 apart (derived); the line is 38.6° / 23.0° off the two seat axes |
| Nut head | Groove r 2.25 for \|y\| 0.99…2.9, `Fillet4` torus r 0.5 to r 2.75 at the flats. Slot floor = the `Cut-Extrude1` R 1.5 cylinder (not Fillet5): z 22.527 at y 0, 24.027 at \|y\| 1.5 (x −184). Sections y 0…3.0 as loops; 3.31 mm² outside the flat outline for 1.5 < \|y\| < 2.9 |
| Trigger blend | Sections at \|y\| 3.75, 3.76, 3.8, 4.0, 4.25, 4.5, 4.76, 4.8, 5.0, 5.2 for each half: 437.8 mm² at 3.76 down to 342.5 at 5.2 (left), lowest z −24.24 to −17.78. Fillet7 is a torus with tube r 20; VarFillet1 and Chamfer4 faces are listed with their limits |
| TriggerSpringSupport | Y ±5.5. Seat d4.2 × 1.0. Fixed by Concentric30 / Coincident35 / Angle1 160°. The d1.6 plate holes on its axis are empty: no pin modelled |
| Closer bushing | Y 2.5…7.5 (mirror −7.5…−2.5). Faces as loops at stow and at the CAD-02 offline full draw. Angle held by `Parallel14` |

**Noticed and fixed in this task.** My reader's `n_out` used the wrong sign convention. Found against the meshes: the builder uses outward = −n_raw if `FaceInSurfaceSense` else +n_raw, checked on every planar face of eight parts with 0 disagreements. The raw field is left as read and flagged in the builder and the snapshot.

## Acceptance
`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`, run from the clone root. The build command is `PY data/cad_exports/tools/build_cad12.py` (prints 150/150).

| # | Line | Result | Evidence |
|---|---|---|---|
| 1 | Read-only, ping first, no save, no configuration switched; values from sketch entities, feature dimensions and analytic faces; merged-snapshot values cited; frame B, Load; source per value | **PASS** | Ping first. Each part was opened alone with options 3; `IsOpenedReadOnly` True, `GetSaveFlag` False and the same mtime are recorded in every `part_*.json`. No configuration was switched; PX2.SLDASM was not opened. `find Assemblies Components Fasteners Bearings -newer Assemblies/PX2.SLDASM` (OneDrive PX2) prints nothing. Values carry `feature`/`dims`. The trigger spot face and sear hole are cited from CAD-02 |
| 2 | CAD-1796096197 (1)–(6) | **PASS** | Keys `closer_bushing`, `nut_stop`, `pivot_pins`, `springs`, `nut_head`, `sear_trigger_contact` |
| 3 | CAD-1796096124: nut–sear distance from exact segments, superseded key named, free-parts caveat; sear flat 0.91 and corner 0.25; Sketch3 | **PASS** | `nut_sear_least_distance` (0.0140 overlap, 0.00098 mm²), `.sear_underside_flat` (0.9159; 0.227 past), `sear_sketch3`. Checks `nut_sear_overlap_from_exact_segments`, `CAD02_0.0949_is_corner_to_notch_arc` |
| 4 | CAD-09.1 lessons: outward normals checked against the body; contacts named by surface; inferences labelled; values from raw with self-checks; no constant check; parts not read listed | **PASS** | `outward_normals.checked_against_CAD01_mesh` (0 disagreements). `on_face` on every outline segment. `assumed` on spring, thread, tapped hole and stop meaning. 150 computed checks. "Not read" below |
| 5 | Requests to TRIG and VIS filed; nothing edited in the CAD; pytest green; CAD-01 vocabulary | **PASS** (pytest: see below) | TRIG-1796122867, VIS-1796122873, plus SUP-1796122879 (screws reach no thread). The provenance words are those of CAD-01/02 |
| 6 | SUP 05:50: TriggerRight y −3.75 and TriggerLeft y 3.75 faces read again, each on its own, trimmed | **PASS** | `trigger_faces_reread`. No vertex on the r 1.25 tap circle (check `TriggerRight_y-3.75_no_vertex_on_r1.25_tap_circle`). Every loop's area equals the API face area to 0.02 mm² (`loops_area_equals_face_area_*`). Analytic joins close below 1e-4 |
| 7 | SUP 06:55: blend sections at four or more y; TriggerSpringSupport; slot floor across y | **PASS** | `trigger_blend` (9–10 sections per half, plus the faces of Fillet7, VarFillet1, Chamfer4 and Fillet4), `trigger_spring_support`, `nut_head.slot.floor.z_floor_by_x_y` |
| 8 | SUP 08:10 (CAD-1796107146): sections at \|y\| 3.8, 4.0, 4.5, 5.0; TriggerSpringSupport faces, seat, pose, mate; slot floor | **PASS** | As line 7. The floor is the Cut-Extrude1 R 1.5, not Fillet5 (corrected in the file) |
| 9 | SUP 11:10 (CAD-1796118163): name or model length; thread engagement per part | **PASS** | The model 23.0 is right as the CAD; the name is that of the parent M3x35. Nut 0.90, sear 2.75, TriggerRight 2.75 on r 1.35 (`pivot_pins`). No rename |

Tests: `PY -m pytest -q` on this tree after CORE-30 (merged on main, classifies `2026-12-01_asbuilt_3.json` and `2026-12-01_CAD-12_raw` in drift KNOWN_*): **510 passed, 0 failed, exit 0** (session 5, 2026-12-01 evening, MSI). `tests/test_drift.py` alone: 127 passed. Builder rerun: 150/150, snapshot sha256 0dce708d… unchanged. (Sessions 1-4: `tests/test_drift.py` failed with exit 3 until CORE-30 added the two entries; drift.py was never edited on this branch.)

No test, threshold, preset or check definition was touched. `git diff origin/main HEAD --name-status` shows only added files under `data/cad_exports/`, `data/cad_snapshots/2026-12-01_asbuilt_3.json`, `docs/cad/CAD-12*` and this report.

**One check I defined, then split before submitting.** "Every loop closes to 1e-4" failed on joins between a spline or intersection edge and an arc, by up to 0.0026 mm. These are SolidWorks tolerant edges, a real property of the B-rep. The check now applies to analytic joins (all pass). The spline-join gaps are reported as data (`loop_join_gaps`, max 0.0026) and are not checked. The loop-area check (loops against the exact face area) was added at the same time and covers the loops as a whole.

## Assumptions
- The r 1.35 last 8.0 mm of the M3x35-23 is the thread: `assumed` (no thread feature).
- The d2.5 holes in MirrorSliderBody_OutPlateV2 are tapped M3: `assumed` (tap-drill size, no cosmetic thread read).
- A spring between the trigger spot face and the TriggerSpringSupport seat, and one in the sear hole: `assumed`. Nothing in the CAD says so.
- `GetDocumentDependencies2` lists suppressed components: `assumed` from the API documentation. IgliCoating-4, suppressed in Load, is in the list.
- Placement uses the CAD-01 Load transforms (CAD-02: unchanged to 5e-6 mm). Full draw uses CAD-02's offline transform, not a solve.

## Alternatives considered
- **Sections.** I used a body intersection with a 0.001 mm box in the part document, which gives exact edges and an exact area. The alternative, a CAD-01 mesh slice, is chord-limited to about 0.03 mm. The box was kept and the mesh used only for the rotation sweep and the sear-hole ray, both labelled derived.
- **Normals.** The raw API sense and the mesh disagreed with my first rule. I took the mesh as the arbiter, face by face.

## What I did not do or check
- **Nothing that needs PX2.SLDASM open**: no assembly interference, no full-draw solve, no Preload read. The supervisor's note forbids assembly-wide work.
- **M3x6-1 and M3x4-1** (the screws that hold the trigger halves together): placement from mates only; their part documents were not read, so their y extents are not given.
- Trigger sections at \|y\| 4.70–4.75 failed in the modeler (error 1058) on both halves; 4.76 and 4.8 are given instead.
- What `Cut-Extrude2` of MidPlate2 and the sear's `Sketch3` were made for is not in the CAD.
- TRIG-16's 1.878 mm² outside the flats is not reproduced. Which y it refers to is not stated, and the read gives 0.20 to 3.31 mm² depending on y.
- The rotation sweep and the sear-hole ray use STL meshes (chord about 0.03 mm), and the parts are free in the saved pose.
- No figure for the trigger blend; the data is in the file.

## For the next lane
- **TRIG** (TRIG-1796122867): keys `nut_sear_least_distance`, `sear_trigger_contact`, `nut_head`, `trigger_blend`, `trigger_faces_reread`, `trigger_spring_support`, `springs`, `pivot_pins`, `closer_bushing`, `nut_stop`. Use the blend sections for 3.75 < \|y\| < 5.25, not CAD-02's outer-face band. In the saved pose the nut bears on its corner and the sear's chamfer vertex is inside the nut (case law v1).
- **VIS** (VIS-1796122873): the gap is corrected; `pivot_pins` gives the y extents per part.
- **SUP / CAD-03** (SUP-1796122879): the pivot screws engage no thread in the CAD (tip flush at −10.5; a 25 mm screw would reach −12.5). The TriggerSpringSupport has no pin in its d1.6 holes. CAD-02's "empty d3.0 hole" is withdrawn.
- **CORE**: `2026-12-01_asbuilt_3.json` is a new snapshot and must be classified in `KNOWN_SNAPSHOTS`; the drift detector stops on unknown files.
