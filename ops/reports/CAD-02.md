# CAD-02 As-built snapshot for the twin
Branch `task/CAD-02`, second rework (after audits CAD-02.1 and CAD-02.2), 2026-12-01. Read-only: no SolidWorks file was changed or saved. `PX2.SLDASM` file time is 2026-11-30 07:04:33 before and after (1796018673.264). `python -m pytest -q`: exit code 0, 132 progress dots and no F or E (this run prints no count line), run on the tree of commit c3144ee; the commits after it change the report, the change log and one provenance string in the snapshot, and no test reads the snapshot.

All numbers are geometry read from the CAD (nominal), nothing measured, unless labelled `assumed`. "Derived" means computed from that geometry by the builder, with the method in the file. 0 values are `measured`.

**PC.** No hang in either rework session. Second rework: one read-only open of PX2.SLDASM, five calls, `whats_wrong` empty, save flag False at close, closed without saving. First rework: three read-only opens, every call under 15 s. (First session: one 10 min hang on `cylinders()` over 16 components, killed and logged.)

## Result
`data/cad_snapshots/2026-12-01_asbuilt.json` (about 220 kB), built by `data/cad_exports/tools/build_cad02.py` from `data/cad_exports/2026-12-01_CAD-02_raw/`. The builder reads only committed files and exits 1 if a self-check fails: 57/57 pass. Change log: `docs/cad/CAD_CHANGES_2026-12-01.md` (13 entries).

| Headline | Value |
|---|---|
| Frame | Load world = B, landmark residual ≤ 0.0035 mm. Preload: x_B = x_P + 231.7239 |
| Load pose vs CAD-00 | 202 resolved components, max \|dR\| 4.9e-11, max \|dT\| 5e-6 mm |
| Linkage | R 86.4 (`D6@Sketch1@PlateArm`), L 125.4 (`D14@Sketch1@PlateMidarmV2`); α stow 7.013°, pin pitch 22.825 |
| Full draw (α 133.6°) | rear pin x −180.794 (handoff −180.8). Offline placement, not a SolidWorks solve |
| Nut pivot | B(−185.9867, 16.0). The simulator's nut is a different nut (below) |
| Trigger | stepped: whole outline for \|y\| 0…3.75 (lowest z −42.93, reach 49.03 from the pivot); upper lobe only for \|y\| 3.75…5.25 (z −17.67, reach 23.89). One local cut: Ø4.2 spot face on the rear tab, \|y\| < 2.1 only |
| Finger edge | R 26 arc (`D2@Sketch1@TriggerLeft`), 12.54…45.92 mm from the pivot. No pad feature |
| Load primary string | **164.810 per half** in the handoff convention; the 2026-11-29 read gives 166.495 (HANDOFF 166.50): −1.685 mm |
| Load secondary string | **165.0165 per side** in the handoff convention (4 segments, 2 of them construction); handoff model 165.0199 (HANDOFF 165.02): −0.0034 mm |
| Cable posts | CableKnob-1 (−188.1868, +27.6769), CableKnob-2 (−188.1868, −27.7769), z 18.0…22.0. Grooved: torus major R 7.5, minor R 1.5 at z 20.0, lips 0.25 mm; the cable lies in the groove |
| Limb section | 25.0 × 5.0 stadium (`D2@Sketch3` 20.0 + 2 × `D1@Sketch3` 2.5) |
| Cam / string z | LeftCam z 23.279 Load / 23.400 Preload. `Parallel2` (0.1213 mm gap) vs `Coincident18` |
| Lever grip | ArmSpacer centroid B(−13.351, −4.186), R 216.77 (`assumed` point; ArmSpacer spans R 203.21–227.46) |
| Materials as assigned | nut, sear, triggers 6061-T6 (SS); midarm 7075-T6 (SN) |

### Answers to audit CAD-02.2
| # | Finding | Answer | Where |
|---|---|---|---|
| 1 | Secondary length in the handoff convention left empty, reason not true | Fixed. Value 165.0165 = construction line 116.3911 (post centre to cam end point) + solid splines 31.5124 + 13.9621 + construction spline 3.1509, each with its end points; the chain is built by end-point continuity from a new read that pairs every spline with its ends. Handoff model run today: 165.0199 = span 116.4167 + wrap 48.6032. Difference −0.0034 mm. The chain ends 0.0026 mm from the model's fixed point. Sentence corrected in the change log §12 and in answer 3 below | key `strings.Load.secondary.length_mm.handoff_convention_per_side`; checks `secondary_handoff_convention_sum_vs_handoff_model`, `..._chain_is_continuous`, `secondary_chain_ends_at_handoff_fixed_point`; raw `raw_secondary_segments_v3.json`, `handoff_secondary_model.json` |
| 2 | Cable on the knob reported as a CAD error | Withdrawn. Every face of both knobs read: one torus (centre B(−188.1868, +27.6769, 20.0001) on CableKnob-1 and (−188.1868, −27.7769, 20.0001) on CableKnob-2, major 7.5, minor 1.5, face z 18.526…21.475, 168.157 mm²), R 7.5 cylinders only at z 18.0…18.25 and 21.75…22.0 (11.781 mm² each), two chamfer cones, M6 countersunk hole. `D1@Sketch1` 1.5, `D2@Sketch1` 7.5, `D3` = `D4` 0.5, `D1@Chamfer1` 0.25. Cable centre circle = groove centre circle to 0.0001 mm. (c) removed from the change log; the "cable on the knob surface" candidate is withdrawn by SUP-1796089500 | key `strings.anchors.secondary.cable_posts.*.groove`, `.correction`; checks `secondary_cable_centreline_is_knob_groove_centre_circle`, `knob_R7.5_cylinders_are_two_lips_only`; raw `raw_cableknob_v3.json` |
| 3 | Trigger y 0 outline is not the largest section at the tab notch | Fixed. `Cut-Extrude3` read: cylinder R 2.1, axis (0.147, 0, 0.989) through B(−224.272, 0, 6.237), y 0…2.1 per half, `D1@Sketch8` 4.2, `D1@Cut-Extrude3` 1.0, floor 6.927 mm² per half. Band 0 now carries an `exception` naming the notch, its y range and the straight tab edge that closes it; `spot_face` gives the feature. New check: of the sampled points of the y 3.75 and y 5.25 outlines, 51 lie outside the y 0 outline, all 51 in the notch, deepest 1.000 mm. So the y 0 outline is the largest section everywhere else. "Largest" wording corrected in the snapshot and below | key `latch_polygons.parts.Trigger*.stack.bands[0].exception`, `.stack.spot_face`, `.stack.y0_outline_vs_other_faces`; checks `y0_outline_contains_other_faces_except_spot_face_*`, `spot_face_*`; raw `raw_latch_cuts_v3.json` |

Also done in this rework, not asked:
- **Sear `Cut-Extrude1` read** (was "not read"): Ø1.6 blind hole 2.5 deep, y −0.8…0.8, mouth centre B(−206.527, 12.534), floor centre B(−204.779, 10.746), floor 2.011 mm². Material behind the floor: 1.85 mm along the axis, **1.17 mm** least from the floor edge to the sear outline (derived). Same place as the auditor's read; the auditor's wall estimate was about 1.0. Key `latch_polygons.parts.Sear-1.stack.blind_hole`. Sent to TRIG (TRIG-1796089507).
- **What places the primary kink, read** (was "not established"): see "Noticed" 1. It corrects what I told STR and SUP in the first rework.

### Answers to audit CAD-02.1
| # | Finding | Answer | Where |
|---|---|---|---|
| 1 | Trigger outline and finger values were the upper lobe only | Fixed. Every y-face of nut, sear and both trigger halves is exported with y level, outward normal, exact face area and loops, plus a `stack` giving the y band of each outline. Trigger `outer_loop` is now the y 0 face. Finger values recomputed on the blade: lowest point (−212.83, −42.93), max radius 49.03, front edge 12.54…45.92, and a table of moment arms at eight heights. The blade is not prismatic: flat at \|y\| 3.75 is 119.1 mm² against 317.4 mm² of outline (`VarFillet1` 0…5 mm) | keys `latch_polygons.parts.*.layers`, `.stack`, `trigger_finger`; checks `trigger_blade_below_lobe`, `finger_front_edge_R26_reaches_blade` |
| 2 | String anchors missing; the reason given was not true | Fixed. The sketches are read with `ISketch.GetLines2` / `GetArcs2` / `GetSketchSegments`. Primary: centreline point (−183.6434, 0, 25.389), kink arc R 1.5 about (−182.1434, 3.5236), span to the cam at (−66.8367, 14.9580), fork (−48.2575, 56.0578). Secondary: loop R 7.5 about (−188.1868, 27.6769, 20.0), junction (−175.1242, 32.7136, 20.0), cam end (−79.589, 69.5503, 21.1689). Both CableKnob cylinders are in the file. My numbers equal the auditor's to 1e-4 | key `strings.anchors`, `strings.Load.*.sketch` |
| 3 | String lengths unusable, bracket without basis | Fixed. Lengths are sums of sketch segments, each sum listing what it contains: primary 164.810 (handoff convention), 184.234 to the cam fork, end loop 47.822, all solid segments 232.056. The body figures are kept as raw volume and area and marked "not a length". Secondary: 165.0165 in the handoff convention (answer 1 of audit CAD-02.2; the first rework wrongly said the convention could not be recovered); every segment equals the 2026-11-29 read (plan deviation 0.0006 mm) | key `strings.Load.*.length_mm`, `vs_handoff_2026-11-29` |
| 4 | Limb thickness "not readable", width from a mesh | Fixed. 25.0 × 5.0 from the sweep profile dimensions; the mesh is only a cross-check (25.000) | key `limb`; check `limb_section_25x5` |
| 5 | Nut-pivot explanation not supported | Fixed. The file now says the simulator polygon is a different nut: flank R 6.750 about N(−1.249, −0.028) against NutV2 R 5.4652 about N(−0.003, −1.000); simulator pivot 0.0016 mm off its shelf line, CAD bore 1.0000 mm below the CAD shelf line. TRIG told: replace polygon and pivot together | key `nut_pivot.discrepancy_1mm`; check `sim_nut_is_not_NutV2_outline`; request TRIG-1796087102 |
| 6 | Builder not the same on both PCs; typed values | Fixed. The two handoff files used for comparisons are committed in the raw folder; no path outside the repository is read; a missing input raises. Materials, limb card, 3D sketch line and the 202-component comparison now come from raw files. Rebuilt in a scratch copy with the home folder pointed elsewhere: byte-identical | `cmp` command below |

### Noticed in the rework, none corrected
1. **The Load primary string kink is set by the nut's width, not by the nut's angle.** Read from the 19 relations of `Sketch2`: the straight and the span meet at a corner B(−183.6433, 4.9000); `D3@Sketch2` = 1.5 runs from an entity outside the sketch (the sketch's only point reference is a NutV2 vertex) to that corner, and NutV2's side face is at y 3.4: 3.4 + 1.5 = 4.9. With the R 1.5 kink (`D4`) the arc centre is 4.9 − 1.5·tan(85.079°/2) = 3.5236, as read. On the 2026-11-29 read the same corner is at y 6.750 = 5.250 + 1.5 (derived). So 164.81 is the string drawn round the 6.8 mm NutV2 and 166.50 the string drawn round something 10.5 wide. **This corrects the first rework**, which said the kink follows a nut that is free to turn. Not identified: which NutV2 vertex (the nearest in plan is 1.5254 mm from the corner, so D3 acts along y), and what the reference was on 2026-11-29. STR-1796089504, SUP-1796089500.
2. **The −y cable is drawn 0.100 mm off its groove.** The string is mirrored about y 0; CableKnob-2 sits at y −27.7769 (the A. Handles 0.05 mm offset, seen twice).
3. **`Plane2` of the secondary string has broken references** to the CableKnob and Tensioner faces.
4. Withdrawn (audit CAD-02.2 finding 2): the cable is not inside the knob; it lies in the knob's groove.
5. **Both Load strings are 0.121 mm lower than on 2026-11-29** (25.389 vs 25.51). The Load cam z error appeared after that read.
6. **`PinPathsLocal` draws the rear path 1.000 mm longer** at the front than the master sketch; `RearPin_TravelLimit` reads 0…165.340 mm (saved pose 164.342).
7. **The sear has 1.17 mm of material behind the floor of its Ø1.6 blind hole** (derived; what the hole is for is `assumed`). Under the 2 mm look-closely line, in a string-holding part.
8. From the first session, still true: closer bushing 5.9 mm tall in a 4.2 mm slot at full draw (`Parallel14`); sear 0.095 mm from a nut corner in the saved pose (free parts); no nut stop in the CAD.

## Acceptance
`PY` = the task interpreter. Run from the clone root.

| # | Line | Result | Number | Command |
|---|---|---|---|---|
| 1 | Linkage, slots, pin paths, nut pivot, latch polygons, string anchors, each with its source | **PASS** | Linkage and slots as in the table. Pin paths derived from the slot caps and equal to the drawn `PinPaths` sketch to 1e-3 (rear −183.5197…−19.1797 at z 6; front from −163.5197, arc R 17 about (−15.2097, 0)). Latch parts as y-layers. Anchors as in finding 2 | `PY data/cad_exports/tools/build_cad02.py` (57/57); keys `linkage`, `slots`, `pin_paths`, `nut_pivot`, `latch_polygons`, `strings.anchors` |
| 2 | 1 mm nut pivot discrepancy resolved or explained | **PASS** (explained: the CAD value stands; the simulator used another nut shape pivoted on its shelf line) | CAD z 16.0; flank R 5.4652 vs 6.750; outline distance mean 0.252, max 0.605 mm | key `nut_pivot.discrepancy_1mm` |
| 3 | CORE-1796070246 item 3 | **PASS**, 1 value not readable and 1 not in the CAD, with reasons | 2x2 slider outer y end 14.5. 4.3x0 inner y end 3.2. PlateSliderV3 y 8.1…10.0, t 1.9. String seat: 3 mm channel in C from (−2.656, 18.669) to (−3.025, 20.727); handoff C(−2.8, 19.5) is 0.005 mm off its axis. Nut stops: **not in the CAD**. Finger pad radius: **not readable** (no pad feature); front edge given, 12.54…45.92 mm. Nut/sear contact radius 5.465 (saved pose, free parts), y overlap 6.8. Limb 25.0 × 5.0, card E 40 GPa (`assumed`). Load string lengths: primary 164.810 per half (handoff convention), 232.056 all solid segments; secondary 165.0165 per side (handoff convention), 292.022 all solid segments per side | keys `y_extents`, `string_seat`, `nut_stop_angles`, `trigger_finger`, `nut_sear_contact`, `limb`, `strings` |
| 4 | Items 1 and 2: what makes the offsets | **PASS** | Midarm: A. Arm `Coincident3` + `Distance1` = 0.55 (1.05 would centre the pair): face to face as designed, +0.5 offset reads as an error. Handles: HandleMiddle `D1@Boss-Extrude1` = 21.1 on a 21.0 body with one-sided PX2 `Coincident5`: 0.05 mm, a modelling choice. No edit | key `midarm_and_handles_offsets` |
| 5 | Full-draw pose as a third set of transforms, without saving | **PASS, with a caveat** | 31 components placed offline; rear pin −180.794 vs −180.8. Not a SolidWorks solve. A drag in memory was tried and does not move the mechanism (0.0026 mm of carriage motion for 12.7 mm requested). What is needed is filed (SUP-1796087111) | key `full_draw_pose`; checks `fd_*` |
| 6 | CORE-1796080245: grip point and materials | **PASS** | Grip = ArmSpacer centroid B(−13.351, −4.186), R 216.774 (`assumed` point). Materials as assigned, from `GetMaterialPropertyName2` | keys `lever_grip`, `materials` |
| 7 | STR-1796079948: z band, cam z, the mate behind 0.12 mm | **PASS** | Load: cam z 23.279, string z 23.889–26.889. Preload: 23.400, 24.000–27.000. `Parallel2` (Load, 0.1213 gap) vs `Coincident18` (Preload). Reads as an error in Load | key `cam_and_string_z` |
| 8 | "measured from CAD" replaced in 3 files, pytest green | **PASS** | 0 hits; positions json identical with `provenance` removed | `grep -n -i "measured from CAD" docs/cad/CAD-00_baseline_2026-11-30.md data/cad_snapshots/2026-11-30_CAD-00_positions.json ops/reports/CAD-00.md` prints nothing |

Reproduction without the home folder (finding 6):
`mkdir X; git archive HEAD data | tar -x -C X; cd X; USERPROFILE=<empty dir> HOME=<empty dir> PY data/cad_exports/tools/build_cad02.py; cmp data/cad_snapshots/2026-12-01_asbuilt.json <clone>/data/cad_snapshots/2026-12-01_asbuilt.json` → 57/57, identical (rerun after the last builder edit; sha256 716df6dc…76d9 both sides).

No test, threshold or check definition was touched: `git diff origin/main HEAD -- tests tools px2_twin data/presets ops/run` is empty.

## Assumptions
- **Grip point** at the ArmSpacer centroid: `assumed` (no CAD feature).
- **Full draw** is α = 133.6° exactly (CAD_CHANGES_2026-11-29 §1). Pin-centre travel = slot end cap ∓ 1.45; it equals the drawn path.
- **Closer bushings** translated only at full draw, because `Parallel14` is active.
- **Trigger y bands** are derived from two extrusion depths (5.25 and 1.5); inside the first band the outline is the y 0 section, the largest except at the spot-face notch (\|y\| < 2.1 only); the blade narrows toward \|y\| 3.75.
- **Which spline is the cam wrap**: the only solid spline longer than the chord of the spline that starts at the span end (43.1967 against a chord of 40.178). Derived.
- **Outward normals** of the y-faces are the raw surface normal with the sign flipped; checked on the outermost faces of all four parts.
- **Limb card** E 40 GPa, 900 MPa: `assumed` (the card says "typical").
- **Landmark references** from HANDOFF §2.

## Alternatives considered
- **Full-draw pose.** (a) offline placement; (b) drag in memory; (c) temporary mate in memory. (b) was tried and fails. (c) is a mate edit and was not done in a read-only task. (a) kept; (c) requested.
- **Trigger outline to publish as `outer_loop`.** Outer face (first issue) or mid-plane face. Mid-plane: it contains the blade and is the largest section except at the spot-face notch, which the band now states. The lobe is kept as its own layer.
- **String length to publish.** Body volume/area (first issue) or sketch segments. Segments, with each sum's content stated.

## What I did not do or check
- **No SolidWorks solve and no interference check at full draw.**
- **Which NutV2 vertex the primary kink refers to**, and what it referred to on 2026-11-29: not identified. The relation's outside entity gives no coordinates through the API; the y 5.250 of 2026-11-29 is derived from that day's read.
- **What sits in the sear hole and what bears on the trigger spot face**: not established.
- **The handoff secondary model** was run, not reviewed: its 165.0199 is the model's own number (`handoff_secondary_model.json`), used for comparison only.
- **Preload string sketches were not read** (configuration not switched in the rework). Preload string z bands are from the first session; Preload lengths are not given.
- **The rounded blade surfaces of the trigger** are not in the snapshot, only the planar faces and the fillet dimensions. Which edges carry the nut fillets and the sear chamfer was not read by me; the snapshot quotes the auditor's read (audit CAD-02.2) with that attribution. The trigger fillet radii by edge were not read.
- **`MirrorA. Cam-3` warning** seen by the auditor after `EditRebuild3` in memory: I ran no rebuild; `whats_wrong` on the assembly as opened is empty. Not looked into.
- **Limb path dimensions** D1 300, D2 290, D4 40°: values only.
- **Spline edges.** 22 of 102 tessellated spline edges have loose ends in the first raw read. The trigger flat at \|y\| 3.75 contains 1 (left) and 2 (right); its polygon area still equals the exact face area to 0.006 mm². The 11 PlateArm spline edges are left out of the lever reach (227.462 is the farthest vertex).
- **I did not correct** any offset, the `Parallel2` gap, the string references or the materials.
- **No pytest reads the new snapshot.** `trigger_finger` lost the keys `max_radius_below_pivot_mm` and `segments_below_pivot_minus_10` (they described the lobe); no code in the repository reads them.

## For the next lane
- **TRIG.** Use `latch_polygons.parts.<part>.stack` and `.layers`, not a single outline. Nut pivot z 16.0 with the NutV2 polygon. The finger position on the R 26 edge is yours to assume and label. Requests TRIG-1796087102, TRIG-1796089507 (spot-face band, sear hole floor 1.17 mm).
- **STR.** CAD Load primary half 164.810 against 166.50 in `geom.py`; the CAD value is the string drawn round the 6.8 mm NutV2 (kink corner at y 3.4 + 1.5), the handoff value round a 10.5 wide reference; decide which is the design value. Secondary 165.0165 against 165.02: unchanged. Use the Preload string z (24.0–27.0). Request STR-1796087108, corrected by STR-1796089504.
- **BAL.** The 461 / 579 mm body figures include end loops and post loops; they are not string lengths.
- **CORE.** Keys: `y_extents`, `string_seat.value_C`, `lever_grip`, `materials`, `limb.width_mm.value`, `limb.thickness_mm.value`, `strings.Load.primary.length_mm`, `strings.anchors`, `nut_pivot`, `strings.Load.secondary.length_mm.handoff_convention_per_side.value`, `nut_stop_angles.status = "not read"`, `trigger_finger.finger_pad_radius_mm = null`. Add the file to `KNOWN_SNAPSHOTS`.
- **VIS.** `latch_polygons.parts.*.layers` is the data for showing the trigger parts as stacks. `full_draw_pose.transforms` uses the CAD-01 convention (`p_B = p·R + T`).
- **CAD-03 candidates, for SUP**: `Distance1` 0.55 → 1.05; the Load limb clamp gap (the auditor points at LimbClamp-2's 20.1213 mm box before touching `Parallel2`); HandleMiddle 21.1; closer bushing orientation; primary string kink reference; secondary string `Plane2` references and mirror; `PinPathsLocal` +1 mm. Request SUP-1796087111. "Cable on the knob surface" is withdrawn (SUP-1796089500).
- **CAD-09** can cite from this snapshot instead of reading: the knob groove, the sear hole and the material behind its floor, the trigger spot face, the relations that place the primary kink.
- **Backup.** `OneDrive\PX2\_backups\PX2_backup_2026-12-01_CAD-02_SW.zip` (157 files, testzip None, sha256 0c6b1d17…543e). No edit was made after it.
